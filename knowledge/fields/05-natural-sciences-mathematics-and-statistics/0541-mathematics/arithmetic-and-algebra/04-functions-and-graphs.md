---
title: Functions and Graphs
subject: 0541/arithmetic-and-algebra
order: 4
levels: [2, 3]
sources: [active-calculus, wikibooks, proofwiki, wikipedia-en]
further_reading: [mit-ocw]
---
# Functions and Graphs

A function is a rule that turns each input into exactly one output. Functions are how mathematics describes relationships: distance as a function of time, cost as a function of quantity, population as a function of year. This lesson explains what a function is and how to write and graph one, then studies the most important families: linear, quadratic, exponential and logarithmic functions. It ends with composite and inverse functions and with transformations of graphs. These ideas are the doorway to calculus, which is all about how functions change.

## What a function is

A **function** f takes an input x from a set called the **domain** and assigns to it exactly one output, written `f(x)` and read "f of x". The set of outputs actually produced is the **range**.

For example, f(x) = 3x − 1 sends 2 to f(2) = 5 and −1 to f(−1) = −4. The letter x is just a placeholder; f(t) = 3t − 1 is the same function.

The words "exactly one output" matter. The rule "x is sent to a number whose square is x" is not a function, because 4 would be sent to both 2 and −2. On a graph, this gives the **vertical line test**: a curve is the graph of a function if no vertical line crosses it more than once. A circle fails the test; a parabola y = x² passes.

Domains are often limited by what makes sense:

| Function | Natural domain | Range |
|---|---|---|
| f(x) = 2x + 5 | all real numbers | all real numbers |
| f(x) = x² | all real numbers | y ≥ 0 |
| f(x) = 1/x | x ≠ 0 | y ≠ 0 |
| f(x) = √x | x ≥ 0 | y ≥ 0 |
| f(x) = ln x | x > 0 | all real numbers |

A function can be shown as a formula, a table of values, a graph, or a description in words. Moving between these forms is a core skill. To **graph** a function, make a table of x values, compute f(x) for each, plot the points (x, f(x)), and join them with a smooth curve, thinking about what happens between and beyond the plotted points.

## Linear functions

A **linear function** has the form `f(x) = mx + c`, and its graph is a straight line.

- **m is the gradient (slope):** how much y changes when x increases by 1. Between two points (x₁, y₁) and (x₂, y₂), m = (y₂ − y₁)/(x₂ − x₁), "rise over run". A positive gradient slopes upward to the right, a negative one downward, and m = 0 gives a horizontal line.
- **c is the y-intercept:** the value of y where the line crosses the y-axis (at x = 0).

A line through a known point (x₁, y₁) with gradient m has equation `y − y₁ = m(x − x₁)`.

Two lines are **parallel** if they have the same gradient. Two lines are **perpendicular** if the product of their gradients is −1 (when neither is vertical); for example a line of gradient 2 is perpendicular to one of gradient −1/2. A vertical line, such as x = 4, is not a function at all, and its gradient is undefined.

Linear functions model anything that changes at a constant rate: a taxi fare with a fixed charge plus a price per kilometre, or the temperature conversion F = 1.8C + 32.

## Quadratic functions

A **quadratic function** has the form `f(x) = ax² + bx + c` with a ≠ 0. Its graph is a **parabola**, a symmetric U-shape that opens upward if a > 0 and downward if a < 0.

Three forms of a quadratic each reveal different features:

| Form | Example | What it shows |
|---|---|---|
| Standard: ax² + bx + c | x² − 6x + 5 | y-intercept (0, 5) |
| Factorised: a(x − p)(x − q) | (x − 1)(x − 5) | roots x = 1 and x = 5 |
| Vertex (completed square): a(x − h)² + k | (x − 3)² − 4 | vertex (3, −4) |

The **vertex** is the turning point, the minimum if a > 0 or maximum if a < 0. The **axis of symmetry** is the vertical line through it, x = −b/(2a). The roots, if there are any, sit symmetrically on either side of this line.

Quadratics model projectiles (the height of a thrown ball over time), areas, and any situation where you want to find a maximum or minimum, such as the price that maximises revenue.

## Exponential functions

An **exponential function** has the variable in the exponent: `f(x) = a × bˣ` with b > 0 and b ≠ 1. Here a is the starting value f(0) and b is the growth factor per unit of x.

- If b > 1 the function shows **exponential growth**: each step multiplies by the same factor. A bacterial population that doubles every hour follows N = N₀ × 2ᵗ.
- If 0 < b < 1 it shows **exponential decay**: each step multiplies by a factor below 1. A medicine that halves in the body every 8 hours follows a decay curve.

This is the same "repeated multiplier" idea as compound interest. The difference from linear growth is fundamental: linear growth adds the same amount each step, exponential growth multiplies by the same factor. Eventually any exponential growth outpaces any linear growth.

| x | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 10 + 5x (linear) | 10 | 15 | 20 | 25 | 30 | 35 |
| 10 × 2ˣ (exponential) | 10 | 20 | 40 | 80 | 160 | 320 |

The graph of y = bˣ always passes through (0, 1), stays above the x-axis, and approaches the x-axis as an **asymptote** on one side without ever touching it.

A special base is **e ≈ 2.71828**, which arises naturally when growth happens continuously rather than in steps. The function eˣ is called the exponential function, and calculus shows it is the only function (apart from multiples of it) that equals its own rate of change. Continuous growth or decay at rate k is written `N = N₀ e^(kt)`.

## Logarithmic functions

A **logarithm** answers the question "what power?". By definition,

`log_b(x) = y` means exactly the same as `bʸ = x`.

So log₂(8) = 3 because 2³ = 8, and log₁₀(1000) = 3 because 10³ = 1000. The logarithm with base 10 is often written just "log", and the logarithm with base e is the **natural logarithm**, written "ln".

The function y = log_b(x) is the inverse of y = bˣ (see below). Its domain is x > 0, it passes through (1, 0), and it grows without limit but ever more slowly.

The **laws of logarithms** mirror the laws of indices:

| Law | Reason |
|---|---|
| log(xy) = log x + log y | multiplying powers adds exponents |
| log(x/y) = log x − log y | dividing powers subtracts exponents |
| log(xⁿ) = n log x | raising to a power multiplies exponents |
| log_b(b) = 1 and log_b(1) = 0 | b¹ = b and b⁰ = 1 |
| log_b(x) = ln x / ln b | change of base |

The power law is the main tool for solving exponential equations: take logs of both sides and bring the unknown down from the exponent. Logarithms also appear in measuring scales that cover huge ranges, such as the decibel scale for sound and the pH scale for acidity, where each step of 1 means a tenfold change.

## Composite and inverse functions

A **composite function** applies one function and then another. `f(g(x))`, also written (f ∘ g)(x), means "do g first, then f". With f(x) = 3x − 1 and g(x) = x²:

- f(g(2)) = f(4) = 11
- g(f(2)) = g(5) = 25

So order matters: in general f(g(x)) ≠ g(f(x)).

An **inverse function** f⁻¹ undoes f: if f(a) = b then f⁻¹(b) = a, and f⁻¹(f(x)) = x. To find it algebraically, write y = f(x), solve for x in terms of y, then swap the letter names. For f(x) = 3x − 1: y = 3x − 1 gives x = (y + 1)/3, so f⁻¹(x) = (x + 1)/3. Note that f⁻¹(x) means the inverse, not 1/f(x).

Only **one-to-one** functions (where different inputs always give different outputs) have inverses. f(x) = x² is not one-to-one on all real numbers, since f(3) = f(−3) = 9, but if we restrict the domain to x ≥ 0 its inverse is √x. This is exactly why √ is defined to give the positive root.

The graph of f⁻¹ is the **reflection** of the graph of f in the line y = x, because swapping inputs and outputs swaps the coordinates of every point. The domain of f becomes the range of f⁻¹ and vice versa. Exponential and logarithmic graphs are mirror images in this way.

## Transformations of graphs

Once you know the shape of a basic graph, simple changes to the formula move or stretch it in predictable ways. Starting from y = f(x):

| New function | Effect on the graph |
|---|---|
| y = f(x) + a | shift up by a |
| y = f(x + a) | shift left by a (right if a < 0) |
| y = k f(x) | vertical stretch by factor k |
| y = f(kx) | horizontal stretch by factor 1/k |
| y = −f(x) | reflect in the x-axis |
| y = f(−x) | reflect in the y-axis |

Changes *outside* the function act vertically and do what you expect. Changes *inside* act horizontally and do the opposite of what you might expect: f(x + 2) moves the graph 2 units to the **left**, because the output that f used to give at x = 0 now appears at x = −2. For example, y = (x − 3)² − 4 is y = x² shifted 3 right and 4 down, which is why its vertex is (3, −4).

## Worked examples

**Example 1: equation of a line.** Find the equation of the line through (1, 3) and (4, 9), and of the line perpendicular to it through the origin.

1. Gradient: m = (9 − 3)/(4 − 1) = 6/3 = 2.
2. Using y − 3 = 2(x − 1): y = 2x + 1.
3. Check (4, 9): 2 × 4 + 1 = 9.
4. A perpendicular line has gradient −1/2, and through the origin c = 0, so y = −x/2.

**Example 2: features of a parabola.** Find the vertex, roots and y-intercept of y = x² − 6x + 5.

1. Complete the square: x² − 6x + 5 = (x − 3)² − 9 + 5 = (x − 3)² − 4.
2. Vertex: (3, −4), a minimum because the x² coefficient is positive. Axis of symmetry: x = 3, which agrees with −b/(2a) = 6/2.
3. Roots: (x − 1)(x − 5) = 0, so x = 1 and x = 5, symmetric about x = 3.
4. y-intercept: set x = 0, giving y = 5.

**Example 3: exponential growth.** A culture starts with 500 bacteria and doubles every 3 hours. When will there be 8,000?

1. Model: N = 500 × 2^(t/3), with t in hours.
2. Set 500 × 2^(t/3) = 8,000, so 2^(t/3) = 16.
3. Since 16 = 2⁴, t/3 = 4, so t = 12 hours.

**Example 4: solving with logarithms.** A population grows by 4% per year. How long until it doubles?

1. Model: P = P₀ × 1.04ᵗ. Doubling means 1.04ᵗ = 2.
2. Take natural logs: t ln 1.04 = ln 2.
3. t = ln 2 / ln 1.04 ≈ 0.6931 / 0.0392 ≈ 17.7 years.

**Example 5: an inverse function.** Find the inverse of f(x) = (2x + 1)/(x − 3), x ≠ 3.

1. Write y = (2x + 1)/(x − 3) and multiply out: y(x − 3) = 2x + 1, so xy − 3y = 2x + 1.
2. Collect x terms: xy − 2x = 3y + 1, so x(y − 2) = 3y + 1.
3. x = (3y + 1)/(y − 2). Swap letters: f⁻¹(x) = (3x + 1)/(x − 2), x ≠ 2.
4. Check: f(4) = 9/1 = 9, and f⁻¹(9) = 28/7 = 4.

## Common mistakes

- Reading f(x + 2) as a shift to the right. It shifts left.
- Writing f⁻¹(x) as 1/f(x). The inverse undoes f; the reciprocal is something else.
- Composing in the wrong order: f(g(x)) means apply g first.
- Using the gradient formula with the coordinates mixed up, such as (y₂ − y₁)/(x₁ − x₂).
- Assuming exponential growth is "fast linear growth": exponential growth multiplies, linear growth adds.
- Splitting a log across a sum: log(x + y) is not log x + log y.
- Taking the log of zero or a negative number, which is undefined for real numbers.
- Forgetting to restrict the domain before finding an inverse of a function that is not one-to-one.

## Key terms

- **Function**: a rule assigning exactly one output to each input in its domain.
- **Domain**: the set of allowed inputs.
- **Range**: the set of outputs the function actually produces.
- **Gradient**: the rate of change of a linear function, rise over run.
- **Parabola**: the U-shaped graph of a quadratic function.
- **Vertex**: the turning point of a parabola.
- **Exponential function**: a function a × bˣ in which the variable is the exponent.
- **Asymptote**: a line that a graph approaches more and more closely without reaching.
- **Logarithm**: log_b(x) is the power to which b must be raised to give x.
- **Natural logarithm**: the logarithm with base e ≈ 2.71828, written ln.
- **Composite function**: a function formed by applying one function to the output of another.
- **Inverse function**: a function that reverses the effect of another.
- **One-to-one**: a function where distinct inputs always give distinct outputs.

## Check yourself

1. State the domain and range of f(x) = √(x − 2).
Answer: domain x ≥ 2; range f(x) ≥ 0.

2. Find the equation of the line through (−2, 7) with gradient −3.
Answer: y − 7 = −3(x + 2), so y = −3x + 1.

3. Find the vertex of y = 2x² + 8x + 3.
Answer: 2(x + 2)² − 5, so the vertex is (−2, −5).

4. Evaluate log₃(81) and log₂(1/8).
Answer: 4 and −3.

5. Solve 3ˣ = 50, giving x to three decimal places.
Answer: x = ln 50 / ln 3 ≈ 3.561.

6. A 1,000 mg dose of a drug has a half-life of 8 hours. How much remains after 24 hours?
Answer: 24 hours is 3 half-lives, so 1,000 × (1/2)³ = 125 mg.

7. If f(x) = x + 4 and g(x) = 2x, find f(g(x)) and g(f(x)).
Answer: f(g(x)) = 2x + 4; g(f(x)) = 2x + 8.

8. Describe how the graph of y = −(x + 1)² + 3 is obtained from y = x².
Answer: shift 1 left, reflect in the x-axis, then shift 3 up; the vertex is (−1, 3), a maximum.

## Sources and further reading

- [Matt Boelkins, Active Calculus](https://activecalculus.org): the opening chapters treat functions, their graphs, and exponential and logarithmic functions as preparation for rates of change.
- [Wikibooks](https://en.wikibooks.org): the open algebra and precalculus books cover functions, inverses and transformations with exercises.
- [ProofWiki](https://proofwiki.org): precise definitions of function, injection (one-to-one) and inverse, and proofs of the laws of logarithms.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles on functions, the exponential function, the logarithm and e.
- [MIT OpenCourseWare](https://ocw.mit.edu): single-variable calculus courses that build directly on these function families.
