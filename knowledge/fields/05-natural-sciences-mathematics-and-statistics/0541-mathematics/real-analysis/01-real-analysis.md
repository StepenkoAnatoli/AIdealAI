---
title: Real analysis
subject: 0541/real-analysis
order: 1
levels: [6, 7]
sources: [proofwiki, wikipedia-en, wikibooks]
further_reading: [mit-ocw, nlab]
---
# Real analysis

Calculus works astonishingly well, but school calculus leaves its foundations vague. What exactly is a limit? Why must a continuous function that goes from negative to positive cross zero? When can we swap a limit and an integral? Real analysis answers these questions with precise definitions and proofs. Mathematicians such as Cauchy, Weierstrass, Dedekind and Riemann built it in the nineteenth century, partly because intuitive arguments had started to produce wrong results. This lesson covers the completeness of the real numbers, epsilon definitions of limits, continuity, the intermediate value theorem and why it is true, uniform convergence, and the Riemann integral. It assumes calculus and some comfort with reading proofs (see the logic and proof lesson).

## Why the real numbers need an axiom

The rational numbers (fractions) are dense: between any two there is another. Yet they have gaps. There is no rational number whose square is 2. Consider the set

`A = { x rational : x^2 < 2 }`

It is bounded above (by 2, say), but among rational numbers it has no *least* upper bound: for any rational upper bound you pick, there is a smaller rational upper bound, closing in on `√2` without ever reaching it. A number line full of such holes is useless for calculus, where we need limits to exist.

The real numbers fix this with one extra axiom. First, two definitions. A number `M` is an **upper bound** of a set `S` if `s ≤ M` for every `s` in `S`. The **supremum** `sup S` is the least upper bound: an upper bound that is smaller than every other upper bound. The **infimum** `inf S` is the greatest lower bound.

**Completeness axiom (least upper bound property).** Every non-empty set of real numbers that is bounded above has a supremum in the real numbers.

The supremum need not belong to the set. For `S = {1 - 1/n : n = 1, 2, 3, ...} = {0, 1/2, 2/3, 3/4, ...}`, the supremum is 1, which is never reached, and the infimum is 0, which is reached (it is the minimum).

From completeness come the facts calculus relies on:

- **Archimedean property.** For any real `x` there is a whole number `n > x`. Equivalently, `1/n` can be made smaller than any positive number.
- **Monotone convergence theorem.** An increasing sequence that is bounded above converges, namely to the supremum of its terms.
- **Nested intervals.** If `[a_1, b_1] ⊇ [a_2, b_2] ⊇ ...` are closed intervals whose lengths shrink to 0, exactly one point lies in all of them.
- **Bolzano–Weierstrass theorem.** Every bounded sequence has a convergent subsequence.
- **Cauchy completeness.** A sequence whose terms get arbitrarily close to *each other* (a **Cauchy sequence**) converges. This lets us prove convergence without knowing the limit in advance.

## Limits made precise

Informally, `a_n -> L` means the terms get close to `L`. The precise version uses two Greek letters: epsilon (`ε`) for "how close" and a threshold `N` for "how far along".

**Definition.** A sequence `a_n` converges to `L` if for every `ε > 0` there is an `N` such that `|a_n - L| < ε` for all `n > N`.

Read it as a game. A sceptic names a tolerance `ε`, as small as they like. You must reply with a point `N` beyond which every term is within `ε` of `L`. If you can always win, the limit is `L`.

Example: `1/n -> 0`. Given `ε > 0`, choose `N` to be any whole number with `N ≥ 1/ε` (the Archimedean property guarantees one). Then for `n > N`, `|1/n - 0| = 1/n < 1/N ≤ ε`.

For functions, the same idea uses `δ` (delta) for "how near `x` is to `a`".

**Definition.** `lim (x -> a) f(x) = L` if for every `ε > 0` there is a `δ > 0` such that `|f(x) - L| < ε` whenever `0 < |x - a| < δ`.

The condition `0 < |x - a|` means the value at `a` itself does not matter, only values near it.

Example: `lim (x -> 2) (3x - 1) = 5`. We need `|3x - 1 - 5| = 3|x - 2| < ε`. That holds whenever `|x - 2| < ε/3`, so choose `δ = ε/3`.

Nonlinear functions need a small trick, shown in Worked example 1: first restrict `x` to a fixed neighbourhood so that the awkward factor stays bounded.

## Continuity

A function `f` is **continuous at** `a` if `lim (x -> a) f(x) = f(a)`. In epsilon-delta form: for every `ε > 0` there is a `δ > 0` with `|f(x) - f(a)| < ε` whenever `|x - a| < δ`. A function is continuous on a set if it is continuous at every point of it.

An equivalent and often handier test is the **sequential criterion**: `f` is continuous at `a` exactly when `f(x_n) -> f(a)` for every sequence `x_n -> a`. To prove a function is *not* continuous, it is enough to find one sequence that breaks this.

Polynomials, `sin`, `cos` and `e^x` are continuous everywhere; sums, products, quotients (where the denominator is non-zero) and compositions of continuous functions are continuous. An instructive oddity:

- The **Dirichlet function**, 1 at rational numbers and 0 at irrational ones, is continuous nowhere: near every point there are both rationals and irrationals.

A stronger notion is **uniform continuity**: one `δ` works for a given `ε` at every point at once. `f(x) = x^2` is uniformly continuous on `[0, 1]` but not on the whole real line, because the graph gets steeper and steeper. A key theorem says that a function continuous on a closed bounded interval is automatically uniformly continuous there.

## The intermediate value theorem

**Intermediate value theorem (IVT).** If `f` is continuous on `[a, b]` and `y` is any number between `f(a)` and `f(b)`, then `f(c) = y` for some `c` in `[a, b]`.

It sounds obvious: you cannot draw an unbroken curve from below a line to above it without crossing. But it is false over the rationals. The function `f(x) = x^2 - 2` is continuous, negative at 0 and positive at 2, yet it never equals 0 at a rational number. So any proof must use completeness.

**Proof idea.** It is enough to treat `f(a) < 0 < f(b)` and show `f(c) = 0` for some `c` (for other values, subtract `y` from `f`). Let

`S = { x in [a, b] : f(x) < 0 }`

`S` contains `a` and is bounded above by `b`, so by completeness it has a supremum `c`. Now rule out the two bad cases.

- If `f(c) < 0`: by continuity `f` stays negative on a small interval around `c`. Then `c < b` (since `f(b) > 0`), and points a little to the right of `c` belong to `S`, so `c` is not an upper bound. Contradiction.
- If `f(c) > 0`: by continuity `f` stays positive on some interval `(c - δ, c + δ)`. Then no point of `S` lies in `(c - δ, c]`, so `c - δ` is already an upper bound of `S`, and `c` was not the *least* upper bound. Contradiction.

So `f(c) = 0`. Every step uses either continuity or completeness, which shows exactly why both hypotheses are needed.

**Consequences.** Every polynomial of odd degree has a real root (it goes to opposite infinities at the two ends). A continuous function on an interval maps it onto an interval. And the **bisection method** for solving equations is the IVT turned into an algorithm: keep halving an interval on which `f` changes sign. Its partner, the **extreme value theorem**, says a continuous function on a closed bounded interval attains a maximum and a minimum; its proof uses Bolzano–Weierstrass.

## Uniform convergence

Suppose a sequence of functions `f_n` approaches a function `f`. There are two very different meanings.

**Pointwise convergence**: for each fixed `x`, the numbers `f_n(x)` converge to `f(x)`. The rate may differ from point to point.

**Uniform convergence**: the largest gap over the whole domain tends to zero,

`sup over x of |f_n(x) - f(x)| -> 0`

so a single `N` works for every `x` at once.

Why it matters: pointwise limits can destroy good properties.

- `f_n(x) = x^n` on `[0, 1]` consists of continuous functions, but the pointwise limit is 0 for `x < 1` and 1 at `x = 1`, which is discontinuous. The convergence is not uniform: for every `n` there are points just below 1 where `x^n` is still close to 1.
- Let `f_n` equal `n` on the interval `(0, 1/n)` and 0 elsewhere on `[0, 1]`. For each fixed `x`, `f_n(x)` is eventually 0, so the pointwise limit is the zero function. But every `f_n` has integral `n × (1/n) = 1`. The limit of the integrals is 1, the integral of the limit is 0.

Uniform convergence prevents both failures:

- A uniform limit of continuous functions is continuous.
- If `f_n -> f` uniformly on `[a, b]` and each `f_n` is integrable, then `∫ f_n -> ∫ f`.

For series of functions, the **Weierstrass M-test** is the workhorse: if `|g_n(x)| ≤ M_n` for all `x` and `Σ M_n` converges, then `Σ g_n(x)` converges uniformly. This is why power series behave so well inside their radius of convergence, and why `Σ sin(nx)/n^2` is a continuous function.

## The Riemann integral

Calculus defines the integral as a limit of rectangle sums. Analysis asks: for which functions does this limit exist, and what exactly is the limit?

Take a bounded function `f` on `[a, b]` and a **partition** `P` of the interval into pieces `a = x_0 < x_1 < ... < x_n = b`. On each piece let `M_i` be the supremum of `f` and `m_i` its infimum. Define

- the **upper sum** `U(f, P) = Σ M_i (x_i - x_(i-1))`, an overestimate;
- the **lower sum** `L(f, P) = Σ m_i (x_i - x_(i-1))`, an underestimate.

The function is **Riemann integrable** if the best lower estimate (the supremum of the lower sums) equals the best upper estimate (the infimum of the upper sums); this common value is the integral. A practical test:

`f` is integrable if and only if for every `ε > 0` there is a partition with `U(f, P) - L(f, P) < ε`.

Which functions qualify?

- Every continuous function on `[a, b]` (the proof uses uniform continuity).
- Every monotone function on `[a, b]`.
- Bounded functions with finitely many jumps.
- Not the Dirichlet function: every piece of every partition contains rationals and irrationals, so every upper sum is `b - a` and every lower sum is 0.

With this definition the Fundamental Theorem of Calculus can be proved properly. The Riemann integral's limits (it struggles with limits of functions and with very discontinuous functions) led in the early twentieth century to the **Lebesgue integral**, the standard tool of modern analysis and probability.

## Worked examples

**Example 1: an epsilon-delta proof for a quadratic.** Prove `lim (x -> 3) x^2 = 9`.

1. We want `|x^2 - 9| < ε`. Factor: `|x^2 - 9| = |x - 3| |x + 3|`.
2. Control the awkward factor `|x + 3|` first. If we insist `|x - 3| < 1`, then `2 < x < 4`, so `|x + 3| < 7`.
3. Then `|x^2 - 9| < 7 |x - 3|`, which is less than `ε` if `|x - 3| < ε/7`.
4. Choose `δ = min(1, ε/7)`. If `0 < |x - 3| < δ`, both conditions hold and `|x^2 - 9| < 7 × ε/7 = ε`.

**Example 2: the IVT and bisection.** Show that `f(x) = x^3 - x - 1` has a root between 1 and 2, and narrow it down.

1. `f(1) = -1 < 0` and `f(2) = 5 > 0`. `f` is a polynomial, hence continuous, so the IVT gives a root in `(1, 2)`.
2. Midpoint 1.5: `f(1.5) = 0.875 > 0`. Root in `(1, 1.5)`.
3. Midpoint 1.25: `f(1.25) ≈ -0.297 < 0`. Root in `(1.25, 1.5)`.
4. Midpoint 1.375: `f(1.375) ≈ 0.225 > 0`. Root in `(1.25, 1.375)`.
5. Midpoint 1.3125: `f(1.3125) ≈ -0.052 < 0`. Root in `(1.3125, 1.375)`.
6. Each step halves the interval; after four steps it has length `1/16`. The root is about 1.3247.

**Example 3: uniform or not?** Does `f_n(x) = x^n` converge uniformly on `[0, 1/2]`? On `[0, 1)`?

1. On both sets the pointwise limit is 0.
2. On `[0, 1/2]`, the largest value of `|x^n - 0|` is `(1/2)^n`, which tends to 0. Uniform convergence.
3. On `[0, 1)`, the supremum of `x^n` is 1 for every `n` (take `x` close to 1). It does not tend to 0, so the convergence is not uniform.

**Example 4: upper and lower sums.** For `f(x) = x` on `[0, 1]` with `n` equal pieces:

1. On the piece `[(i-1)/n, i/n]` the supremum is `i/n` and the infimum is `(i-1)/n`; each width is `1/n`.
2. `U = (1/n^2)(1 + 2 + ... + n) = (n + 1)/(2n)` and `L = (1/n^2)(0 + 1 + ... + (n - 1)) = (n - 1)/(2n)`.
3. `U - L = 1/n`, which is below any `ε` once `n > 1/ε`. So `f` is integrable, and both sums tend to `1/2`. For `n = 10`: `U = 0.55`, `L = 0.45`.

## Common mistakes

- Choosing `δ` that depends on `x`. In a limit proof `δ` may depend on `ε` and the point `a`, never on the variable `x`.
- Confusing supremum with maximum. A supremum need not be in the set.
- Proving a limit by checking a few values or a graph. Examples suggest; only the definition proves.
- Assuming a pointwise limit of continuous functions is continuous. `x^n` on `[0, 1]` shows otherwise.
- Swapping a limit and an integral without uniform convergence (or another justification such as a convergence theorem for the Lebesgue integral).
- Thinking every bounded function is Riemann integrable. The Dirichlet function is bounded but not integrable.

## Key terms

- **Supremum (least upper bound)**: the smallest upper bound of a set.
- **Completeness axiom**: every non-empty set of reals bounded above has a real supremum.
- **Cauchy sequence**: a sequence whose terms become arbitrarily close to one another.
- **Epsilon-delta limit**: the precise definition of `lim (x -> a) f(x) = L`.
- **Continuity**: `f(x) -> f(a)` as `x -> a`.
- **Uniform continuity**: continuity in which one `δ` serves every point for a given `ε`.
- **Intermediate value theorem**: a continuous function on an interval takes every value between its endpoint values.
- **Pointwise convergence**: `f_n(x) -> f(x)` separately at each `x`.
- **Uniform convergence**: `sup |f_n - f| -> 0` over the whole domain.
- **Weierstrass M-test**: a series of functions bounded term by term by a convergent number series converges uniformly.
- **Upper and lower sums**: over- and under-estimates of an integral built from suprema and infima on a partition.
- **Riemann integrable**: having equal best upper and best lower estimates.

## Check yourself

1. Find the supremum and infimum of `S = { (-1)^n + 1/n : n = 1, 2, 3, ... }`. Are they in `S`?
Answer: The terms are `0, 1.5, -0.667, 1.25, -0.8, ...`. The supremum is `3/2` (at `n = 2`), which is in `S`. The infimum is `-1`, approached by odd terms but never reached.

2. Write an epsilon-delta proof that `lim (x -> 1) (5x + 2) = 7`.
Answer: `|5x + 2 - 7| = 5|x - 1|`. Given `ε > 0`, take `δ = ε/5`. Then `0 < |x - 1| < δ` gives `|5x + 2 - 7| < 5δ = ε`.

3. Show that `x^5 + x - 1 = 0` has a solution between 0 and 1.
Answer: `f(x) = x^5 + x - 1` is continuous, `f(0) = -1 < 0` and `f(1) = 1 > 0`, so by the IVT `f(c) = 0` for some `c` in `(0, 1)`.

4. Does `f_n(x) = x/n` converge uniformly on `[0, 1]`? On the whole real line?
Answer: On `[0, 1]` the largest gap from 0 is `1/n -> 0`, so yes. On the real line `|x/n|` is unbounded for every `n`, so the convergence (still pointwise to 0) is not uniform.

5. Explain why `Σ sin(nx)/n^2` defines a continuous function.
Answer: `|sin(nx)/n^2| ≤ 1/n^2` and `Σ 1/n^2` converges, so by the M-test the series converges uniformly. Each term is continuous, so the uniform limit is continuous.

6. Why does the set `{ x rational : x^2 < 2 }` show that the rationals are not complete?
Answer: It is non-empty and bounded above, but its least upper bound would have to be `√2`, which is not rational, so no rational supremum exists.

7. Why is the Dirichlet function on `[0, 1]` not Riemann integrable?
Answer: Every subinterval contains rationals and irrationals, so on every partition the upper sum is 1 and the lower sum is 0. They never get closer than 1.

## Sources and further reading
- [ProofWiki](https://proofwiki.org): proofs of the intermediate value theorem, the monotone convergence theorem, Bolzano–Weierstrass and the Weierstrass M-test.
- [English Wikipedia](https://en.wikipedia.org): articles "Completeness of the real numbers", "(ε, δ)-definition of limit", "Intermediate value theorem", "Uniform convergence" and "Riemann integral".
- [MIT OpenCourseWare](https://ocw.mit.edu): the undergraduate real analysis course (18.100), with lecture notes and problem sets.
- [Wikibooks](https://en.wikibooks.org): the Real Analysis book, a free textbook covering the same ground in more detail.
- [nLab](https://ncatlab.org): pages on real numbers and Dedekind cuts, for a more abstract view of how the reals are built.
