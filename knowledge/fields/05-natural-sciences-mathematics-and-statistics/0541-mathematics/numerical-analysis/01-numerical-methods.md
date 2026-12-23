---
title: Numerical methods
subject: 0541/numerical-analysis
order: 1
levels: [6]
sources: [wikipedia-en, d2l, proofwiki]
further_reading: [mit-ocw]
---
# Numerical methods

Most equations that matter in science and engineering cannot be solved with a neat formula. Nobody has a closed form for the orbit of three gravitating bodies, the airflow over a wing, or the weights of a trained neural network. Instead we compute approximate answers with algorithms, on machines that store numbers with limited precision. **Numerical analysis** is the study of such algorithms: how to design them, how fast they converge, and above all how wrong their answers can be. This lesson covers floating-point arithmetic and its errors, root finding by bisection and Newton's method, polynomial interpolation, numerical integration, solving linear systems, and the idea of numerical stability.

## Floating-point numbers and their errors

Computers store real numbers in **floating point**, a binary version of scientific notation: a sign, a fixed number of significant binary digits (the **significand** or mantissa) and an exponent. The common standard is IEEE 754, first published in 1985. Its **double precision** format uses 64 bits: 1 for the sign, 11 for the exponent and 52 for the fraction, giving 53 significant bits, which is about 15 to 16 decimal digits.

Two consequences follow.

- **Most numbers cannot be stored exactly.** Just as `1/3` has no finite decimal expansion, `0.1` has no finite binary expansion. It is rounded to the nearest representable number. That is why, in almost every programming language, `0.1 + 0.2` gives `0.30000000000000004` and the test `0.1 + 0.2 == 0.3` is false.
- **Relative error is bounded.** The gap between 1 and the next larger double is `2^(-52) ≈ 2.22 × 10^(-16)`, called **machine epsilon**. Each basic arithmetic operation is correct to within a relative error of about half that. One operation is very accurate; the danger is in what happens over many operations.

| Format | Significant bits | Machine epsilon | Typical use |
|---|---|---|---|
| double (64-bit) | 53 | about 2.2e-16 | science, engineering |
| single (32-bit) | 24 | about 1.2e-7 | graphics, many AI models |
| half (16-bit) | 11 | about 9.8e-4 | AI training and inference |
| bfloat16 (16-bit) | 8 | about 7.8e-3 | AI training |

Machine learning deliberately uses low precision, because it halves or quarters memory and speeds up hardware, and neural networks tolerate small errors. bfloat16 keeps the same exponent range as single precision, so it rarely overflows, but it has very few significant digits.

**Catastrophic cancellation.** Subtracting two nearly equal numbers destroys significant digits. Each might be correct to 16 digits, but if they agree in their first 12, the difference has only about 4 correct digits left. For example, `(1 - cos x) / x^2` should be close to `0.5` for small `x`. In double precision with `x = 10^(-8)`, `cos x` rounds to exactly 1, and the formula returns 0, a 100% error. Rewriting it as `2 sin^2(x/2) / x^2`, which is mathematically identical, avoids the subtraction and gives `0.5`.

Other sources of error are **overflow** (results too large to store; doubles go up to about `1.8 × 10^308`), **underflow** (results too small, flushed to 0) and **truncation error**, which is the error of the method itself, such as stopping an infinite series or replacing a derivative by a difference.

## Root finding: bisection

Many problems reduce to solving `f(x) = 0`. The simplest reliable method is **bisection**. If `f` is continuous and `f(a)` and `f(b)` have opposite signs, the intermediate value theorem guarantees a root between `a` and `b`. Then:

1. Compute the midpoint `m = (a + b) / 2`.
2. If `f(m)` has the same sign as `f(a)`, the root is in `[m, b]`; otherwise it is in `[a, m]`.
3. Repeat with the smaller interval.

Each step halves the interval, so after `n` steps the root is pinned down to within `(b - a) / 2^n`. To gain one decimal digit takes about 3.3 steps (since `2^3.3 ≈ 10`). Bisection never fails if the starting signs differ, but it is slow and it needs that sign change. This kind of steady error reduction by a constant factor is called **linear convergence**.

## Newton's method

**Newton's method** uses the derivative. At the current guess `x_n`, replace the curve by its tangent line and find where the tangent crosses zero:

`x_(n+1) = x_n - f(x_n) / f'(x_n)`

Near a simple root, Newton's method converges **quadratically**: the error at each step is roughly a constant times the square of the previous error, so the number of correct digits roughly doubles each step. For `f(x) = x^2 - 2` the formula becomes `x_(n+1) = (x_n + 2/x_n) / 2`, an ancient method for square roots often credited to Babylonian mathematicians. Starting from `x_0 = 1` it reaches full double precision for `sqrt 2` in five steps (see the worked examples).

Newton's method has weaknesses:

- It needs the derivative.
- It can fail from a poor start: if `f'(x_n)` is near 0 the next guess shoots far away, and it can cycle or diverge.
- At a repeated root (where `f'` is also 0) convergence drops to linear.

Practical solvers combine the two ideas: they keep a bracketing interval for safety and take Newton-like steps when these behave. The **secant method** replaces the derivative by the slope through the last two points; it needs no derivative and converges with order about 1.618. Newton's method also extends to systems of equations, using the matrix of partial derivatives (the Jacobian), and to optimisation, where it is applied to the gradient.

## Interpolation

Given data points `(x_0, y_0), ..., (x_n, y_n)` with different `x`'s, there is exactly one polynomial of degree at most `n` that passes through all of them. **Lagrange's form** writes it directly:

`p(x) = Σ y_i L_i(x)`, where `L_i(x) = Π (x - x_j) / (x_i - x_j)` over all `j ≠ i`.

Each `L_i` equals 1 at `x_i` and 0 at the other data points, so the sum hits every `y_i`. Newton's divided differences give the same polynomial in a form that is easier to extend when a new point arrives.

More points do not always mean a better fit. With equally spaced points, high-degree polynomials can swing wildly near the ends of the interval. The classic illustration, found by Carl Runge, is `f(x) = 1 / (1 + 25x^2)` on `[-1, 1]`: as the number of equally spaced points grows, the interpolating polynomials get worse near the ends, not better. This is **Runge's phenomenon**. Two cures:

- Use **Chebyshev nodes**, points bunched toward the ends of the interval, which keep the error under control.
- Use **splines**: low-degree polynomial pieces (usually cubic) joined smoothly. Cubic splines are standard in computer graphics, font design and engineering drawing.

## Numerical integration

To compute `∫ f(x) dx` over `[a, b]` when no antiderivative is available, approximate `f` by simple shapes. Split the interval into `n` pieces of width `h = (b - a) / n`, with points `x_0, ..., x_n`.

- **Trapezoidal rule**: join neighbouring points by straight lines. `T = h [ f(x_0)/2 + f(x_1) + ... + f(x_(n-1)) + f(x_n)/2 ]`. Its error shrinks like `h^2`: halving `h` cuts the error by about 4.
- **Simpson's rule** (`n` even): fit parabolas through each group of three points. `S = (h/3) [ f(x_0) + 4f(x_1) + 2f(x_2) + 4f(x_3) + ... + 4f(x_(n-1)) + f(x_n) ]`. Its error shrinks like `h^4`: halving `h` cuts the error by about 16.

The power of `h` is called the **order** of the method. Higher-order methods reach a given accuracy with far fewer function evaluations, as long as `f` is smooth. In many dimensions, grids become hopeless (10 points per axis in 20 dimensions is `10^20` points), so **Monte Carlo integration**, which averages `f` at random points and has error shrinking like `1/sqrt(N)` regardless of dimension, takes over.

## Solving linear systems

Solving `Ax = b` is the most common task in scientific computing. The direct method is Gaussian elimination, organised as the **LU factorisation** `A = LU`, with `L` lower triangular and `U` upper triangular. Once you have `L` and `U`, solving for any right-hand side is two quick triangular solves. For an `n × n` matrix, elimination costs about `(2/3) n^3` arithmetic operations, so doubling `n` makes it about 8 times slower.

**Pivoting.** Elimination divides by the pivot entries. A tiny pivot creates huge multipliers that magnify rounding errors. **Partial pivoting** swaps rows so that the largest available entry in the column becomes the pivot. It costs little and makes elimination reliable in practice; library routines always do it.

**Conditioning.** Some problems are sensitive whatever algorithm you use. The **condition number** `κ(A) = ‖A‖ ‖A^(-1)‖` bounds how much a relative change in `b` can be magnified in `x`. A rough rule: you may lose about `log10 κ` decimal digits. If `κ ≈ 10^10`, a double-precision answer may have only about 6 correct digits. A large condition number is a property of the problem, not a fault of the method, so no algorithm can fully fix it.

For very large systems, especially **sparse** ones (mostly zeros), as arise from discretising physics on a mesh, **iterative methods** such as Jacobi, Gauss-Seidel and conjugate gradients improve a guess step by step and need only matrix-vector products. Gradient descent, used to train neural networks, is a close relative.

## Stability

An algorithm is **numerically stable** if it does not amplify the small errors that rounding inevitably introduces. Two problems can be mathematically identical yet behave completely differently in floating point.

**An unstable recurrence.** The integrals `I_n = ∫ x^n e^(x-1) dx` from 0 to 1 satisfy `I_n = 1 - n I_(n-1)` (by integration by parts), starting from `I_0 = 1 - 1/e`. All `I_n` are positive and decrease toward 0. But running the recurrence forward multiplies any error in `I_0` by `n` at each step, so by step `n` the initial rounding error of about `10^(-16)` has been multiplied by `n!`. Since `20! ≈ 2.4 × 10^18`, the computed `I_20` is complete nonsense (see the worked examples). Running the same recurrence **backward**, `I_(n-1) = (1 - I_n) / n`, divides errors by `n` at each step. Even starting from the crude guess `I_30 = 0`, it produces `I_20` and `I_0` correct to full precision.

**Stiff differential equations.** Euler's method for `y' = -λ y` takes steps `y_(k+1) = (1 - hλ) y_k`. The true solution decays, but the computed one decays only if `|1 - hλ| ≤ 1`, that is `h ≤ 2/λ`. With `λ = 100` and step `h = 0.03`, the factor is `1 - 3 = -2`, and the computed solution doubles in size and flips sign every step. Problems with very fast components like this are called **stiff**, and they need implicit methods that remain stable for large steps.

The general lesson: the order in which you do mathematically equivalent operations matters, and good numerical software is designed so that errors shrink, or at least do not grow.

## Worked examples

**Example 1: Newton's method for `sqrt 2`.** Use `x_(n+1) = (x_n + 2/x_n)/2` from `x_0 = 1`.

| Step | `x_n` | Error `|x_n - sqrt 2|` |
|---|---|---|
| 1 | 1.5 | 0.0858 |
| 2 | 1.416666667 | 0.00245 |
| 3 | 1.414215686 | 2.1 × 10^(-6) |
| 4 | 1.414213562375 | 1.6 × 10^(-12) |
| 5 | 1.414213562373095 | 0 (to double precision) |

Correct digits go roughly 1, 2, 5, 11, 16: about doubling each step. For comparison, bisection on `[1, 2]` after 7 steps has only reached the interval `[1.4140625, 1.421875]`.

**Example 2: trapezoid versus Simpson.** Approximate `∫ e^x dx` from 0 to 1. The exact value is `e - 1 ≈ 1.718281828`.

| `n` | Trapezoid | Error | Simpson | Error |
|---|---|---|---|---|
| 2 | 1.753931 | 0.0356 | 1.718861 | 5.8 × 10^(-4) |
| 4 | 1.727222 | 0.00894 | 1.718319 | 3.7 × 10^(-5) |
| 8 | 1.720519 | 0.00224 | 1.718284 | 2.3 × 10^(-6) |

Halving `h` divides the trapezoid error by about 4 (`0.00894 / 0.00224 ≈ 4.0`) and the Simpson error by about 16 (`3.7 / 0.23 ≈ 16`), exactly as the orders 2 and 4 predict.

**Example 3: an ill-conditioned system.** Solve `x + y = 2`, `x + 1.0001 y = 2.0001`. The answer is `x = 1, y = 1`. Now change the second right-hand side by just `0.0001` to `2.0002`: the answer becomes `x = 0, y = 2`. A change of 0.005% in the data moved the answer completely. The condition number of this matrix is about 40,000, so about 4 to 5 digits can be lost. The two equations describe almost parallel lines, whose crossing point is very sensitive.

**Example 4: the unstable recurrence.** Compute `I_n = 1 - n I_(n-1)` forward from `I_0 = 1 - 1/e ≈ 0.632120559` in double precision. The values start well: `I_1 ≈ 0.367879`, `I_10 ≈ 0.0838771`. By `I_18` the computed value is negative (`≈ -0.0295`), which is impossible for the integral of a positive function, and the computed `I_20 ≈ -30.19`. The true value, found by the backward recurrence and confirmed by direct numerical integration, is `I_20 ≈ 0.0455449`.

**Example 5: avoiding cancellation in the quadratic formula.** The roots of `x^2 - 10^8 x + 1 = 0` are about `10^8` and `10^(-8)`. The usual formula computes the small root as `(10^8 - sqrt(10^16 - 4)) / 2`, subtracting two nearly equal numbers; in double precision this gives about `7.45 × 10^(-9)`, which is 25% wrong. Using the fact that the product of the roots is `c/a = 1`, the small root is `1 / (large root) = 10^(-8)`, accurate to full precision.

## Common mistakes

- Testing floating-point numbers for exact equality. Compare with a tolerance, such as `|a - b| < 10^(-9) × max(|a|, |b|)`.
- Believing that more digits printed means more accuracy. A result can be printed to 16 digits and be wrong in the first.
- Assuming more interpolation points always improve the fit. With equally spaced points, Runge's phenomenon can make it worse.
- Starting Newton's method far from the root and trusting the result without checking.
- Computing `A^(-1)` and then multiplying by `b` to solve `Ax = b`. Factorising and back-substituting is cheaper and more accurate.
- Blaming the algorithm for an ill-conditioned problem, or blaming the problem for an unstable algorithm. They are different things.
- Using a step size that is too large for a stiff equation and taking the exploding output seriously.

## Key terms

- **Floating point**: storing numbers as sign, significand and exponent, with limited precision.
- **Machine epsilon**: the gap between 1 and the next representable number; about `2.2 × 10^(-16)` in double precision.
- **Catastrophic cancellation**: loss of significant digits when subtracting nearly equal numbers.
- **Truncation error**: the error of a method itself, separate from rounding.
- **Bisection**: root finding by repeatedly halving a bracketing interval.
- **Newton's method**: root finding by following tangent lines; converges quadratically near a simple root.
- **Order of convergence**: how fast the error shrinks; linear, quadratic and so on.
- **Interpolation**: finding a function through given data points.
- **Runge's phenomenon**: wild oscillation of high-degree interpolation with equally spaced points.
- **Trapezoidal and Simpson's rules**: integration methods of order 2 and 4.
- **LU factorisation**: writing `A` as lower times upper triangular, the matrix form of elimination.
- **Partial pivoting**: choosing the largest available pivot to limit error growth.
- **Condition number**: how much a problem can magnify relative errors in its data.
- **Numerical stability**: an algorithm's property of not amplifying rounding errors.

## Check yourself

1. Why does `0.1 + 0.2 == 0.3` evaluate to false in most languages?
Answer: None of 0.1, 0.2 or 0.3 is exactly representable in binary; the rounded sum of the first two differs from the rounded 0.3 in the last bit.

2. Bisection starts on an interval of width 1. How many steps guarantee an error below `10^(-6)`?
Answer: We need `1/2^n < 10^(-6)`, so `2^n > 10^6`; `2^20 ≈ 1.05 × 10^6`, so 20 steps.

3. Write one Newton step for `f(x) = x^3 - 5` starting at `x_0 = 2`.
Answer: `f(2) = 3`, `f'(2) = 12`, so `x_1 = 2 - 3/12 = 1.75`. (The true root is about 1.70998.)

4. Find the polynomial of degree at most 2 through `(0, 1)`, `(1, 3)` and `(2, 7)`.
Answer: Try `p(x) = a + bx + cx^2`: `a = 1`, `1 + b + c = 3`, `1 + 2b + 4c = 7`, giving `b = 1`, `c = 1`. So `p(x) = x^2 + x + 1`.

5. If halving the step size reduces an integration error from `0.032` to `0.002`, what is the method's likely order?
Answer: The error fell by a factor of 16 = `2^4`, so order 4, as for Simpson's rule.

6. A matrix has condition number about `10^12`. Roughly how many correct digits can you expect from double precision?
Answer: About `16 - 12 = 4` digits.

7. For Euler's method on `y' = -50y`, what is the largest stable step size?
Answer: `h ≤ 2/50 = 0.04`.

8. Why is the forward recurrence `I_n = 1 - n I_(n-1)` unstable but the backward one stable?
Answer: Forward, each step multiplies the existing error by `n`; backward, each step divides it by `n`.

## Sources and further reading
- [MIT OpenCourseWare](https://ocw.mit.edu): courses 18.330 Introduction to Numerical Analysis and 18.335 Introduction to Numerical Methods, with notes and problem sets.
- [English Wikipedia](https://en.wikipedia.org): articles "Floating-point arithmetic", "Newton's method", "Runge's phenomenon", "Simpson's rule" and "Condition number".
- [Dive into Deep Learning](https://d2l.ai): the section on numerical stability and initialisation in deep networks, and the chapter on computational performance.
- [ProofWiki](https://proofwiki.org): proofs of the intermediate value theorem and the mean value theorem, which underlie bisection and the error analysis of Newton's method.
