---
title: Limits and derivatives
subject: 0541/calculus
order: 1
levels: [3, 6]
sources: [active-calculus, wikipedia-en, proofwiki]
further_reading: [mit-ocw]
---
# Limits and derivatives

Calculus is the mathematics of change. This lesson builds the first half of it: the idea of a limit, which lets us talk precisely about "getting closer and closer", and the derivative, which measures how fast something changes at a single instant. Derivatives describe the speed of a car, the growth rate of a population, the marginal cost of a product and the slope a machine-learning model follows when it learns. By the end you should be able to compute derivatives of everyday functions by hand and use them to find tangent lines, speeds, and largest and smallest values.

## From average change to instant change

Suppose a car travels 120 km in 2 hours. Its average speed is 120 / 2 = 60 km/h. That is an average rate of change: the change in one quantity divided by the change in another. For any function `f`, the average rate of change from `x = a` to `x = b` is

`(f(b) - f(a)) / (b - a)`

On a graph this number is the slope of the straight line (the secant line) joining the two points `(a, f(a))` and `(b, f(b))`.

But a speedometer does not show an average over two hours. It shows the speed right now. How can we measure change at a single instant, when "change over zero time" would be 0 / 0? The trick is to take shorter and shorter intervals and watch what the averages do.

Take `f(x) = x^2` and look near `x = 3`. Use an interval from 3 to `3 + h`:

| h | average rate (f(3+h) - f(3)) / h |
|---|---|
| 1 | 7 |
| 0.1 | 6.1 |
| 0.01 | 6.01 |
| 0.001 | 6.001 |

The averages settle towards 6. Algebra explains why: `((3+h)^2 - 9) / h = (6h + h^2) / h = 6 + h`, and as `h` shrinks, `6 + h` approaches 6. We say the instantaneous rate of change of `x^2` at `x = 3` is 6. Making "approaches" precise is the job of limits.

## Limits

We write

`lim (x -> a) f(x) = L`

and read it "the limit of f(x) as x approaches a is L". It means that we can make `f(x)` as close to `L` as we like by taking `x` close enough to `a`, but not equal to `a`. The value at `a` itself does not matter; it may not even exist.

A classic example is `f(x) = (x^2 - 4) / (x - 2)`. At `x = 2` the formula gives 0 / 0, which is undefined. Yet for every other `x` we can factor: `(x - 2)(x + 2) / (x - 2) = x + 2`. So near 2 the function behaves exactly like `x + 2`, and

`lim (x -> 2) (x^2 - 4) / (x - 2) = 4`

A quick numerical check agrees: `f(2.1) = 4.1`, `f(2.01) = 4.01`, `f(1.99) = 3.99`.

Some useful facts about limits:

- **Limit laws.** If the separate limits exist, the limit of a sum is the sum of the limits, and the same holds for differences, products, and quotients (as long as the bottom limit is not 0).
- **One-sided limits.** `x -> a+` means approaching from the right, `x -> a-` from the left. A two-sided limit exists only when both one-sided limits exist and are equal.
- **Limits at infinity.** `lim (x -> infinity) 1/x = 0`, because `1/x` gets as small as we like for large `x`. This is how we describe long-run behaviour.
- **A famous limit.** `lim (x -> 0) sin(x) / x = 1` when `x` is measured in radians. Numerically, `sin(0.1)/0.1 ≈ 0.99833` and `sin(0.01)/0.01 ≈ 0.99998`. This limit is the reason the derivative of `sin x` turns out so neatly.

At university level the informal "as close as we like" becomes the epsilon-delta definition: for every `ε > 0` there is a `δ > 0` such that `0 < |x - a| < δ` implies `|f(x) - L| < ε`. In words: for any tolerance around `L`, some window around `a` keeps the outputs within it. You do not need this to compute derivatives, but it makes calculus rigorous.

## Continuity

A function is continuous at `a` if three things hold: `f(a)` is defined, the limit as `x -> a` exists, and the two are equal. Informally, you can draw the graph near `a` without lifting your pen.

Polynomials, `sin`, `cos`, `e^x` are continuous everywhere. `ln x` is continuous for `x > 0`. A rational function such as `1/x` is continuous wherever its denominator is not zero. The function `(x^2 - 4)/(x - 2)` above has a "hole" at `x = 2`: it is not defined there, so it is not continuous there, even though the limit exists.

The **Intermediate Value Theorem** says that if `f` is continuous on `[a, b]` and a number `N` lies between `f(a)` and `f(b)`, then `f(c) = N` for some `c` in between. For example, `f(x) = x^3 - x - 1` gives `f(1) = -1` and `f(2) = 5`, so the equation `x^3 - x - 1 = 0` has a solution between 1 and 2.

## The derivative

The derivative of `f` at `x` is the limit of the average rate of change as the interval shrinks to zero:

`f'(x) = lim (h -> 0) (f(x + h) - f(x)) / h`

If this limit exists, `f` is differentiable at `x`. Geometrically, `f'(x)` is the slope of the tangent line, the line that just touches the curve at that point and points in the direction the curve is heading. Other notations mean the same thing: `dy/dx` (from Leibniz), `df/dx`, and `d/dx [f(x)]`. Calculus was developed independently by Isaac Newton and Gottfried Wilhelm Leibniz in the late seventeenth century.

Let us use the definition once on `f(x) = x^2`:

`(f(x+h) - f(x)) / h = (x^2 + 2xh + h^2 - x^2) / h = 2x + h`

As `h -> 0` this becomes `2x`. So `f'(x) = 2x`, and at `x = 3` the slope is 6, which matches the table earlier.

Differentiability is stronger than continuity. Every differentiable function is continuous, but not the other way round. The absolute value `|x|` is continuous at 0, yet it has a sharp corner there: the slope is -1 from the left and +1 from the right, so no single tangent exists and `|x|` is not differentiable at 0.

The derivative is itself a function. Its derivative, `f''(x)`, is the second derivative. If `f` gives position, `f'` gives velocity and `f''` gives acceleration. The second derivative also describes the bending of a graph: `f'' > 0` means concave up (shaped like a cup), `f'' < 0` concave down (shaped like a cap).

## Rules of differentiation

Using the limit definition every time would be slow, so we prove general rules once and then apply them. Here `c` is a constant and `f`, `g` are differentiable functions.

| Rule | Formula |
|---|---|
| Constant | `d/dx [c] = 0` |
| Power | `d/dx [x^n] = n x^(n-1)` (any real `n`) |
| Constant multiple | `d/dx [c f(x)] = c f'(x)` |
| Sum and difference | `d/dx [f ± g] = f' ± g'` |
| Product | `d/dx [f g] = f' g + f g'` |
| Quotient | `d/dx [f / g] = (f' g - f g') / g^2` |
| Chain | `d/dx [f(g(x))] = f'(g(x)) · g'(x)` |

And the derivatives of some standard functions:

| Function | Derivative |
|---|---|
| `e^x` | `e^x` |
| `a^x` | `a^x ln a` |
| `ln x` | `1/x` (for `x > 0`) |
| `sin x` | `cos x` |
| `cos x` | `-sin x` |
| `tan x` | `sec^2 x` = `1 / cos^2 x` |

(Trigonometric rules assume radians.) The number `e ≈ 2.71828` is special precisely because `e^x` is its own derivative: the slope of its graph at any point equals its height.

The chain rule handles functions inside functions. To differentiate `(2x + 1)^5`, treat it as an outer function `u^5` with inner function `u = 2x + 1`. The outer derivative is `5u^4`, the inner derivative is 2, so the result is `5(2x + 1)^4 · 2 = 10(2x + 1)^4`. A good habit: "differentiate the outside, leave the inside alone, then multiply by the derivative of the inside".

For example, `d/dx [x^2 sin x] = 2x sin x + x^2 cos x`, not the product of the derivatives, `2x cos x`.

## Using derivatives

**Tangent lines and approximation.** The tangent line to `y = f(x)` at `x = a` is `y = f(a) + f'(a)(x - a)`. Near `a`, the tangent line is a good stand-in for the curve. This is linear approximation. For `f(x) = sqrt(x)` at `a = 4`, `f(4) = 2` and `f'(x) = 1 / (2 sqrt x)`, so `f'(4) = 1/4`. Then `sqrt(4.1) ≈ 2 + 0.25 × 0.1 = 2.025`. The true value is about 2.02485, so the approximation is off by less than 0.0002.

**Motion.** If `s(t)` is position, then velocity is `v(t) = s'(t)` and acceleration is `a(t) = v'(t)`. A positive velocity means moving forward; the object is momentarily at rest when `v(t) = 0`.

**Increasing, decreasing and extreme values.** Where `f' > 0` the function rises; where `f' < 0` it falls. A local maximum or minimum of a differentiable function can only occur where `f'(x) = 0` (or where `f'` does not exist). These are critical points. To classify one:

- **First derivative test:** if `f'` changes from positive to negative, it is a local maximum; from negative to positive, a local minimum.
- **Second derivative test:** at a critical point, `f'' < 0` means local maximum, `f'' > 0` local minimum, and `f'' = 0` means the test tells you nothing.

For example, `f(x) = x^3 - 3x` has `f'(x) = 3x^2 - 3 = 3(x - 1)(x + 1)`, so critical points at `x = -1` and `x = 1`. `f''(x) = 6x` is negative at -1 (local maximum, `f(-1) = 2`) and positive at 1 (local minimum, `f(1) = -2`).

On a closed interval `[a, b]`, a continuous function always has a largest and smallest value (the Extreme Value Theorem). To find them, check the critical points inside the interval and the two endpoints, and compare.

**Optimisation.** For problems asking for the best choice (least material, most profit), the method is: write the quantity to optimise as a function of one variable, find where its derivative is zero, then check that point really gives the best value.

## Derivatives and machine learning

AI systems learn by adjusting millions or billions of parameters to make an error, the loss, as small as possible. The main tool is **gradient descent**.

Imagine a single parameter `w` and a loss `L(w) = (w - 3)^2`, smallest at `w = 3`. The derivative `L'(w) = 2(w - 3)` tells us the slope. If the slope is negative, increasing `w` lowers the loss; if positive, decreasing `w` lowers it. So we repeatedly step against the slope:

`w_new = w - η L'(w)`

where `η` (eta), the learning rate, is a small positive number. Starting from `w = 0` with `η = 0.1`:

- Step 1: `L'(0) = -6`, so `w = 0 - 0.1 × (-6) = 0.6`
- Step 2: `L'(0.6) = -4.8`, so `w = 0.6 + 0.48 = 1.08`
- Step 3: `L'(1.08) = -3.84`, so `w = 1.464`

Each step closes 20% of the remaining gap to 3. Real models have many parameters, so they use a **gradient**, the list of partial derivatives for every parameter. Computing it with the chain rule, layer by layer through a neural network, is the algorithm called **backpropagation**. Too large a learning rate overshoots; too small makes learning crawl.

## Worked examples

**Example 1: a polynomial.** Find the derivative of `f(x) = 3x^4 - 5x^2 + 7x - 2` and the slope of the graph at `x = 1`.

1. Apply the power rule term by term: `3 · 4x^3 = 12x^3`, `-5 · 2x = -10x`, `7 · 1 = 7`, and the constant `-2` gives 0.
2. So `f'(x) = 12x^3 - 10x + 7`.
3. At `x = 1`: `f'(1) = 12 - 10 + 7 = 9`. The graph is rising with slope 9 there.

**Example 2: a thrown ball.** A ball is thrown upwards from a 20 m cliff. Its height after `t` seconds is `h(t) = 20 + 15t - 4.9t^2` metres (ignoring air resistance). When does it reach its highest point, and how high is it?

1. Velocity: `v(t) = h'(t) = 15 - 9.8t`.
2. At the top the ball is momentarily still, so `v(t) = 0`: `t = 15 / 9.8 ≈ 1.53` s.
3. `h''(t) = -9.8 < 0`, so this is a maximum.
4. Height: `h(1.5306) = 20 + 15(1.5306) - 4.9(1.5306)^2 ≈ 31.48` m.

**Example 3: tangent line with the chain rule.** Find the tangent line to `y = (2x + 1)^5` at `x = 0`.

1. Point: `y(0) = 1^5 = 1`, so the point is `(0, 1)`.
2. Derivative by the chain rule: `y' = 10(2x + 1)^4`, so the slope at 0 is `10 × 1 = 10`.
3. Tangent: `y = 1 + 10(x - 0)`, that is `y = 10x + 1`.

**Example 4: an open box.** From a 12 cm by 12 cm square of card, you cut equal squares of side `x` from each corner and fold up the sides. What `x` gives the largest volume?

1. The base becomes `(12 - 2x)` by `(12 - 2x)` and the height is `x`, so `V(x) = x(12 - 2x)^2`, with `0 < x < 6`.
2. Product and chain rules: `V'(x) = (12 - 2x)^2 + x · 2(12 - 2x)(-2) = (12 - 2x)(12 - 2x - 4x) = (12 - 2x)(12 - 6x)`.
3. `V'(x) = 0` at `x = 6` (gives no box) or `x = 2`.
4. `V'` is positive for `x < 2` and negative between 2 and 6, so `x = 2` is a maximum.
5. `V(2) = 2 × 8^2 = 128` cm³.

## Common mistakes

- Thinking the limit at `a` must equal `f(a)`. The limit ignores the value at `a`; they agree only when `f` is continuous.
- Treating 0 / 0 as 0, 1 or "undefined, so no limit". It is an indeterminate form: simplify, factor or estimate before deciding.
- Differentiating a product by multiplying derivatives: `(fg)' ≠ f'g'`.
- Forgetting the inner derivative in the chain rule, e.g. writing `d/dx sin(3x) = cos(3x)` instead of `3 cos(3x)`.
- Assuming every critical point is a maximum or minimum. `x^3` has `f'(0) = 0`, but 0 is neither.
- Forgetting to check endpoints when finding the largest or smallest value on a closed interval.
- Believing a continuous function must be differentiable. `|x|` is a counterexample at 0.

## Key terms

- **Limit**: the value `f(x)` approaches as `x` approaches `a`, regardless of `f(a)` itself.
- **Continuous**: `f(a)` exists and equals the limit of `f(x)` as `x -> a`.
- **Derivative**: `f'(x) = lim (h -> 0) (f(x + h) - f(x)) / h`, the instantaneous rate of change and slope of the tangent line.
- **Tangent line**: the line `y = f(a) + f'(a)(x - a)` touching the graph at `x = a`.
- **Chain rule**: the derivative of `f(g(x))` is `f'(g(x)) g'(x)`.
- **Critical point**: a point where `f'(x) = 0` or `f'` does not exist.
- **Second derivative**: the derivative of the derivative; acceleration, and a measure of concavity.
- **Gradient descent**: an algorithm that minimises a function by repeatedly stepping against its derivative or gradient.

## Check yourself

1. Evaluate `lim (x -> 3) (x^2 - 9) / (x - 3)`.
Answer: Factor to `(x - 3)(x + 3) / (x - 3) = x + 3`, so the limit is 6.

2. Differentiate `f(x) = 4x^3 - 2/x`.
Answer: Write `2/x = 2x^(-1)`. Then `f'(x) = 12x^2 + 2x^(-2) = 12x^2 + 2/x^2`.

3. Differentiate `g(x) = e^(3x) sin x`.
Answer: Product rule with the chain rule: `g'(x) = 3e^(3x) sin x + e^(3x) cos x`.

4. A particle has position `s(t) = t^3 - 6t^2 + 9t`. When is it at rest?
Answer: `v(t) = 3t^2 - 12t + 9 = 3(t - 1)(t - 3)`, so at `t = 1` and `t = 3`.

5. Is `f(x) = |x - 2|` differentiable at `x = 2`? Explain.
Answer: No. It is continuous there, but the slope is -1 on the left and +1 on the right, so the graph has a corner and no tangent line.

6. Use linear approximation to estimate `sqrt(9.2)`.
Answer: At `a = 9`, `f(9) = 3` and `f'(9) = 1/6`, so `sqrt(9.2) ≈ 3 + 0.2/6 ≈ 3.0333` (true value about 3.0332).

7. A farmer has 100 m of fence for a rectangular pen. Which dimensions give the largest area?
Answer: With width `x`, length is `50 - x` and area `A = x(50 - x)`. `A'(x) = 50 - 2x = 0` gives `x = 25`, a 25 m by 25 m square with area 625 m².


## Sources and further reading
- [Matt Boelkins, Active Calculus](https://activecalculus.org): chapters 1 to 3 on understanding the derivative, computing derivatives and using them, with many guided activities.
- [MIT OpenCourseWare](https://ocw.mit.edu): the single variable calculus course (18.01) with lecture videos, notes and problem sets on limits and differentiation.
- [English Wikipedia](https://en.wikipedia.org): articles "Limit of a function", "Derivative", "Chain rule" and "Gradient descent" for overviews and history.
- [ProofWiki](https://proofwiki.org): proofs of the product, quotient and chain rules and of the limit of sin(x)/x.
