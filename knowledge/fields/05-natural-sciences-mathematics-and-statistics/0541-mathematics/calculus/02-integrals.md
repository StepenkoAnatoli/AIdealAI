---
title: Integrals
subject: 0541/calculus
order: 2
levels: [3, 6]
sources: [active-calculus, wikipedia-en, proofwiki]
further_reading: [mit-ocw]
---
# Integrals

The derivative tells us how fast something changes. The integral answers the opposite question: if we know the rate of change, how much has built up in total? Integrals compute areas, distances travelled from a speed record, total water poured into a tank, the work done by a force and the probability that a measurement falls in a range. This lesson starts with area as a sum of thin rectangles, reaches the Fundamental Theorem of Calculus that links integrals to derivatives, practises the main techniques, and ends with simple differential equations, the language science uses to describe change. It assumes you know the derivative rules from the previous lesson.

## Accumulation and area

Suppose a car's speed is a constant 60 km/h for 2 hours. The distance is 60 × 2 = 120 km. On a graph of speed against time, that is the area of a rectangle of height 60 and width 2. The pattern holds generally: **the area under a rate graph is the total amount accumulated**.

When the rate changes, the region under the graph is curved, so we approximate it with rectangles. Split the interval `[a, b]` into `n` equal pieces of width `Δx = (b - a)/n`, build a rectangle on each piece whose height is the function's value at some point in that piece, and add the areas. This is a **Riemann sum**:

`Σ f(x_i) Δx`

Take `f(x) = x^2` on `[0, 1]` with `n = 4`, so `Δx = 0.25`.

- Left endpoints (0, 0.25, 0.5, 0.75): `0.25 × (0 + 0.0625 + 0.25 + 0.5625) = 0.21875`
- Right endpoints (0.25, 0.5, 0.75, 1): `0.25 × (0.0625 + 0.25 + 0.5625 + 1) = 0.46875`

Because `x^2` is increasing, the left sum underestimates and the right sum overestimates. With more rectangles both close in on the true area:

| n | right-endpoint sum |
|---|---|
| 4 | 0.46875 |
| 10 | 0.385 |
| 100 | 0.33835 |
| 1000 | 0.33383 |

The sums approach 1/3. The **definite integral** is defined as this limit:

`∫ from a to b of f(x) dx = lim (n -> infinity) Σ f(x_i) Δx`

The long S, `∫`, comes from "sum" (it is Leibniz's notation), and `dx` reminds us of the thin width `Δx`. So `∫ from 0 to 1 of x^2 dx = 1/3`.

When `f` dips below the x-axis, the rectangles have negative heights, so the integral counts that area as negative. The definite integral is therefore a **signed area**: area above the axis minus area below it.

## Properties of the definite integral

A few rules follow directly from the definition as a sum:

- `∫ from a to b of [f(x) + g(x)] dx = ∫ f dx + ∫ g dx` (integrals of sums split)
- `∫ from a to b of c f(x) dx = c ∫ from a to b of f(x) dx` (constants come out)
- `∫ from a to b + ∫ from b to c = ∫ from a to c` (intervals join)
- `∫ from a to a = 0`, and swapping the limits flips the sign: `∫ from b to a = -∫ from a to b`
- The **average value** of `f` on `[a, b]` is `(1 / (b - a)) ∫ from a to b of f(x) dx`. It is the height of the rectangle with the same area. For `sin x` on `[0, π]` the integral is 2, so the average value is `2/π ≈ 0.637`.

## The Fundamental Theorem of Calculus

Computing limits of sums for every problem would be painful. The Fundamental Theorem of Calculus (FTC), developed by Newton and Leibniz in the seventeenth century, gives a shortcut by connecting integrals to derivatives. It has two parts.

**Part 1.** If `f` is continuous and we define the accumulation function

`A(x) = ∫ from a to x of f(t) dt`

then `A'(x) = f(x)`. In words: the rate at which area accumulates under a curve is the height of the curve. Picture sliding the right edge of the region a tiny distance `h`. The extra area is a thin strip of width `h` and height about `f(x)`, so the area grows at rate `f(x)`.

**Part 2.** If `F` is any function with `F'(x) = f(x)` (an **antiderivative** of `f`), then

`∫ from a to b of f(x) dx = F(b) - F(a)`

We often write this as `[F(x)] from a to b`. Check it on our example: an antiderivative of `x^2` is `x^3/3`, so `∫ from 0 to 1 of x^2 dx = 1/3 - 0 = 1/3`. All those rectangles collapse into one subtraction.

The intuition for Part 2 is the "net change" idea. If `F'` is the rate of change of `F`, adding up rate × small time over the whole interval must give the total change in `F`, which is `F(b) - F(a)`. Distance travelled is the integral of velocity; the change in water volume is the integral of the flow rate.

## Antiderivatives

Finding antiderivatives means running the derivative rules backwards. The **indefinite integral** `∫ f(x) dx` stands for the whole family of antiderivatives, written with a constant `+ C`, because adding any constant does not change a derivative.

| Function | Antiderivative |
|---|---|
| `x^n` (n ≠ -1) | `x^(n+1) / (n+1) + C` |
| `1/x` | `ln|x| + C` |
| `e^x` | `e^x + C` |
| `e^(kx)` | `e^(kx) / k + C` |
| `sin x` | `-cos x + C` |
| `cos x` | `sin x + C` |

Always check an antiderivative by differentiating it. For example, `d/dx [x^4/4 + 3x] = x^3 + 3`, so `∫ (x^3 + 3) dx = x^4/4 + 3x + C`.

Note the special case `n = -1`: the power rule would divide by zero, and the answer is a logarithm instead. That is why `∫ from 1 to 4 of (1/x) dx = ln 4 ≈ 1.386`.

## Techniques of integration

Differentiation is mechanical: there is a rule for every combination. Integration is harder, and some simple-looking functions, such as `e^(-x^2)`, have no antiderivative that can be written with elementary functions at all (their integrals are computed numerically or given special names). Two techniques cover a great many cases.

**Substitution** reverses the chain rule. If the integrand contains a function `g(x)` and also its derivative `g'(x)`, set `u = g(x)`, so `du = g'(x) dx`. For `∫ 2x (x^2 + 1)^3 dx`, let `u = x^2 + 1`; then `du = 2x dx`, and the integral becomes `∫ u^3 du = u^4/4 + C = (x^2 + 1)^4 / 4 + C`. For a definite integral, change the limits too: when `x` runs from 0 to 1, `u` runs from 1 to 2, giving `(2^4 - 1^4)/4 = 15/4`.

**Integration by parts** reverses the product rule:

`∫ u dv = u v - ∫ v du`

For `∫ x e^x dx`, choose `u = x` (it gets simpler when differentiated) and `dv = e^x dx`. Then `du = dx` and `v = e^x`, so `∫ x e^x dx = x e^x - ∫ e^x dx = (x - 1) e^x + C`. Check: the derivative of `(x - 1)e^x` is `e^x + (x - 1)e^x = x e^x`.

When no technique works, computers use **numerical integration**: better versions of the rectangle idea, such as the trapezoidal rule and Simpson's rule, which give very accurate answers quickly.

## Applications

- **Area between curves.** The area between `y = f(x)` on top and `y = g(x)` below from `a` to `b` is `∫ (f - g) dx`. Between `y = x` and `y = x^2` on `[0, 1]` (where `x ≥ x^2`) it is `1/2 - 1/3 = 1/6`.
- **Displacement and distance.** `∫ v(t) dt` gives displacement (net change of position). To get total distance, integrate the speed `|v(t)|`, which means splitting the interval wherever `v` changes sign.
- **Totals from rates.** If water flows into a tank at `r(t) = 10 - 2t` litres per minute, the amount added in the first 5 minutes is `∫ from 0 to 5 of (10 - 2t) dt = [10t - t^2] = 50 - 25 = 25` litres.
- **Volumes, work, mass, probability.** Slicing a solid into thin discs gives volume; force × small distance summed gives work; and in statistics, the probability that a continuous random variable falls between `a` and `b` is the integral of its density over `[a, b]`.

## Simple differential equations

A **differential equation** is an equation involving an unknown function and its derivatives. Instead of telling you a quantity directly, it tells you how the quantity changes. Physics, biology, chemistry and economics are full of them, because rules about change are often easier to state than the final answer.

The simplest kind is `dy/dx = f(x)`: just integrate. More interesting is when the rate depends on the quantity itself.

**Exponential growth and decay.** If a population grows at a rate proportional to its size,

`dy/dt = k y`

then the solution is `y(t) = y_0 e^(kt)`, where `y_0` is the starting amount. Check: the derivative of `y_0 e^(kt)` is `k y_0 e^(kt) = k y`. With `k > 0` this is growth (bacteria, compound interest); with `k < 0` it is decay (radioactive material, a drug leaving the bloodstream). The doubling time is `ln 2 / k` and the half-life for decay is `ln 2 / |k|`.

**Separation of variables.** For an equation like `dy/dx = x y`, move all `y` terms to one side and all `x` terms to the other: `(1/y) dy = x dx`. Integrate both sides: `ln|y| = x^2/2 + C`, so `y = A e^(x^2/2)` for some constant `A`. An **initial condition** such as `y(0) = 3` fixes `A = 3`. Solving with an initial condition is called an initial value problem.

**Newton's law of cooling.** A hot object cools at a rate proportional to the gap between its temperature `T` and the room temperature `T_env`:

`dT/dt = -k (T - T_env)`

Separating variables gives `T(t) = T_env + (T_0 - T_env) e^(-kt)`. The gap shrinks exponentially, so the object approaches room temperature but never quite reaches it in the model.

**Euler's method.** Most differential equations cannot be solved by formula, so we step forward numerically. Starting at a known point, use the slope there to take a small straight step: `y_new = y + h · (slope at current point)`. For `dy/dx = y` with `y(0) = 1`, two steps of size `h = 0.5` give `y(0.5) ≈ 1.5` and `y(1) ≈ 2.25`. Ten steps of size 0.1 give about 2.594. The exact answer is `e ≈ 2.718`; smaller steps get closer. Weather forecasts and engineering simulations rely on far more refined versions of this idea.

## Worked examples

**Example 1: a definite integral with the FTC.** Evaluate `∫ from 1 to 3 of (3x^2 + 2x) dx`.

1. Antiderivative: `x^3 + x^2` (check: its derivative is `3x^2 + 2x`).
2. Evaluate at the limits: `F(3) = 27 + 9 = 36` and `F(1) = 1 + 1 = 2`.
3. Subtract: `36 - 2 = 34`.

**Example 2: displacement versus distance.** A particle moves with velocity `v(t) = 3t^2 - 12` m/s for `0 ≤ t ≤ 3`. Find its displacement and the total distance it travels.

1. Antiderivative of `v`: `t^3 - 12t`.
2. Displacement: `(27 - 36) - 0 = -9` m. It ends 9 m behind where it started.
3. For distance, find where `v = 0`: `3t^2 = 12`, so `t = 2`. The velocity is negative before 2 and positive after.
4. From 0 to 2: `(8 - 24) - 0 = -16`, so 16 m backwards.
5. From 2 to 3: `(27 - 36) - (8 - 24) = -9 + 16 = 7`, so 7 m forwards.
6. Total distance: `16 + 7 = 23` m.

**Example 3: bacterial growth.** A culture starts with 500 bacteria and doubles every 3 hours. Assuming `dy/dt = ky`, how many are there after 10 hours?

1. Solution form: `y(t) = 500 e^(kt)`.
2. Doubling in 3 hours: `e^(3k) = 2`, so `k = ln 2 / 3 ≈ 0.2310` per hour.
3. After 10 hours: `y(10) = 500 e^(10 × 0.2310) = 500 × 2^(10/3) ≈ 5040` bacteria.

**Example 4: cooling coffee.** Coffee at 90 °C is placed in a 20 °C room. After 10 minutes it is 60 °C. When will it reach 40 °C?

1. Model: `T(t) = 20 + 70 e^(-kt)`.
2. Use the data: `60 = 20 + 70 e^(-10k)`, so `e^(-10k) = 40/70 = 4/7`, and `k = ln(7/4)/10 ≈ 0.0560` per minute.
3. Set `T = 40`: `20 = 70 e^(-kt)`, so `e^(-kt) = 2/7` and `t = ln(3.5) / k ≈ 22.4` minutes.

**Example 5: substitution.** Evaluate `∫ from 0 to 1 of 2x (x^2 + 1)^3 dx`.

1. Let `u = x^2 + 1`, `du = 2x dx`. When `x = 0`, `u = 1`; when `x = 1`, `u = 2`.
2. The integral becomes `∫ from 1 to 2 of u^3 du = [u^4/4] from 1 to 2 = (16 - 1)/4 = 15/4 = 3.75`.

## Common mistakes

- Forgetting `+ C` on an indefinite integral, or adding it to a definite one (it cancels in `F(b) - F(a)`).
- Using the power rule on `1/x`. Its antiderivative is `ln|x|`, not `x^0/0`.
- Treating a definite integral as total area when the function goes below the axis. The integral gives signed area; split the interval to get total area or distance.
- In substitution, changing the variable but not the limits (or mixing `x` limits with a `u` integrand).
- Thinking every function has a neat antiderivative. Many do not; numerical methods are a normal part of calculus.
- Integrating a product by multiplying the separate antiderivatives. There is no simple product rule for integrals; that is why integration by parts exists.
- In a differential equation, applying the initial condition before integrating, or forgetting it, leaving an unknown constant.

## Key terms

- **Riemann sum**: an approximation to an integral by adding the areas of thin rectangles.
- **Definite integral**: the limit of Riemann sums on `[a, b]`; the signed area under a curve, or the net accumulated change.
- **Antiderivative**: a function `F` with `F' = f`.
- **Indefinite integral**: `∫ f(x) dx`, the family of all antiderivatives, written with `+ C`.
- **Fundamental Theorem of Calculus**: integration and differentiation undo each other; `∫ from a to b of f dx = F(b) - F(a)`.
- **Substitution**: an integration technique that reverses the chain rule.
- **Integration by parts**: `∫ u dv = uv - ∫ v du`, reversing the product rule.
- **Differential equation**: an equation relating a function to its derivatives.
- **Initial value problem**: a differential equation together with a starting value that picks out one solution.
- **Euler's method**: a numerical method that follows the slope in small steps to approximate a solution.

## Check yourself

1. Compute `∫ from 0 to 2 of (x^3 - x) dx`.
Answer: Antiderivative `x^4/4 - x^2/2`. At 2: `4 - 2 = 2`; at 0: 0. The integral is 2.

2. Find `∫ (6x^2 - 4/x + e^x) dx`.
Answer: `2x^3 - 4 ln|x| + e^x + C`.

3. If `A(x) = ∫ from 0 to x of cos(t^2) dt`, what is `A'(x)`?
Answer: By FTC Part 1, `A'(x) = cos(x^2)`.

4. Find the area between `y = x` and `y = x^2` from `x = 0` to `x = 1`.
Answer: `∫ from 0 to 1 of (x - x^2) dx = 1/2 - 1/3 = 1/6`.

5. Use integration by parts to find `∫ x cos x dx`.
Answer: With `u = x`, `dv = cos x dx`: `x sin x - ∫ sin x dx = x sin x + cos x + C`.

6. A drug has a half-life of 4 hours. A 200 mg dose is taken. How much remains after 10 hours?
Answer: `200 × (1/2)^(10/4) = 200 × 2^(-2.5) ≈ 35.4` mg.

7. Solve `dy/dx = 2y` with `y(0) = 5`.
Answer: `y = 5 e^(2x)`.

8. Use Euler's method with step 0.5 to estimate `y(1)` for `dy/dx = y`, `y(0) = 1`. Why is the estimate too low?
Answer: `y(0.5) ≈ 1.5`, `y(1) ≈ 2.25`. The true value is `e ≈ 2.718`. The solution curves upward, so each straight step uses a slope that is already out of date and falls below the curve.

## Sources and further reading
- [Matt Boelkins, Active Calculus](https://activecalculus.org): chapters 4 to 7 on the definite integral, the Fundamental Theorem, integration techniques and differential equations.
- [MIT OpenCourseWare](https://ocw.mit.edu): single variable calculus (18.01) for integration, and the introductory differential equations course (18.03) for going further.
- [English Wikipedia](https://en.wikipedia.org): articles "Integral", "Fundamental theorem of calculus", "Riemann sum", "Euler method" and "Newton's law of cooling".
- [ProofWiki](https://proofwiki.org): proofs of the Fundamental Theorem of Calculus and of integration by parts.
