---
title: Sequences and series
subject: 0541/calculus
order: 3
levels: [3, 6]
sources: [active-calculus, wikipedia-en, proofwiki]
further_reading: [mit-ocw]
---
# Sequences and series

Can you add up infinitely many numbers and get a finite answer? Sometimes yes: `1/2 + 1/4 + 1/8 + ...` adds up to exactly 1. Sometimes no: `1 + 1/2 + 1/3 + 1/4 + ...` grows past any number you name, even though its terms shrink towards zero. This lesson makes "adding infinitely many numbers" precise. It starts with sequences and their limits, moves to infinite series and the geometric series, gives the standard tests for deciding whether a series converges, and ends with power series and Taylor series, which let us write functions such as `e^x` and `sin x` as "infinite polynomials" and say exactly how good a finite approximation is. Calculators and much of numerical computing rest on these ideas. The lesson assumes you know limits, derivatives and integrals from the first two calculus lessons.

## Sequences and their limits

A **sequence** is an ordered list of numbers `a_1, a_2, a_3, ...`, usually given by a formula for the `n`-th term. Some examples:

| Formula | First terms | Behaviour |
|---|---|---|
| `a_n = 1/n` | 1, 0.5, 0.333, 0.25, ... | gets closer and closer to 0 |
| `a_n = (n + 1)/n` | 2, 1.5, 1.333, 1.25, ... | approaches 1 |
| `a_n = (-1)^n` | -1, 1, -1, 1, ... | keeps jumping, no limit |
| `a_n = 2^n` | 2, 4, 8, 16, ... | grows without bound |

We say a sequence **converges** to a limit `L` if its terms eventually stay as close to `L` as we like: for any tolerance, however small, there is a point in the sequence after which every term is within that tolerance of `L`. We write `lim (n -> infinity) a_n = L`. A sequence that does not converge **diverges**. The real analysis lesson turns "as close as we like" into a precise epsilon definition; here the intuitive idea is enough.

Useful facts:

- To find `lim (3n^2 + 1)/(2n^2 - n)`, divide top and bottom by `n^2`: `(3 + 1/n^2)/(2 - 1/n)` tends to `3/2`.
- For a fixed number `r`, the sequence `r^n` tends to 0 if `|r| < 1`, equals 1 forever if `r = 1`, and diverges otherwise.
- A sequence that always increases and is bounded above must converge (the **monotone convergence theorem**). This fact depends on the completeness of the real numbers, a theme of the real analysis lesson.

## Infinite series and partial sums

An **infinite series** is a sum `a_1 + a_2 + a_3 + ...`, written `Σ a_n`. We give it meaning through its **partial sums**:

`S_1 = a_1`, `S_2 = a_1 + a_2`, `S_3 = a_1 + a_2 + a_3`, and in general `S_N = a_1 + ... + a_N`.

If the sequence of partial sums converges to a number `S`, we say the series converges and its **sum** is `S`. Otherwise the series diverges. So every question about series is really a question about a sequence.

The first test is a warning sign. If a series converges, its terms must tend to zero, because `a_N = S_N - S_(N-1)` and both partial sums approach the same `S`. Turned around, this is the **divergence test** (or n-th term test): if `a_n` does not tend to 0, the series diverges. For example `Σ n/(n + 1)` diverges because its terms approach 1.

The converse is false, and the **harmonic series** `Σ 1/n` is the famous counterexample. Its terms tend to zero, yet it diverges. Group the terms:

`1 + 1/2 + (1/3 + 1/4) + (1/5 + ... + 1/8) + (1/9 + ... + 1/16) + ...`

Each bracket is at least 1/2 (for example `1/3 + 1/4 > 1/4 + 1/4`), and there are infinitely many brackets, so the partial sums grow without bound. They grow very slowly, roughly like `ln N`, which is why the divergence is not obvious from a calculator.

## Geometric series

A **geometric series** has a fixed ratio `r` between consecutive terms:

`a + a r + a r^2 + a r^3 + ...`

Its partial sums have a closed form. Multiply `S_N = a + ar + ... + ar^(N-1)` by `r` and subtract: `S_N - r S_N = a - a r^N`, so

`S_N = a (1 - r^N)/(1 - r)` for `r ≠ 1`.

If `|r| < 1`, then `r^N -> 0` and the series converges:

`a + ar + ar^2 + ... = a/(1 - r)`

If `|r| ≥ 1` (and `a ≠ 0`), the terms do not shrink to zero, so the series diverges.

Examples:

- `1/2 + 1/4 + 1/8 + ...` has `a = 1/2`, `r = 1/2`, sum `(1/2)/(1/2) = 1`.
- The repeating decimal `0.999...` is `9/10 + 9/100 + ...` with `a = 9/10`, `r = 1/10`, sum `(9/10)/(9/10) = 1`. So `0.999...` equals 1 exactly.
- `0.272727...` is `27/100 + 27/10000 + ...`, sum `(27/100)/(99/100) = 27/99 = 3/11`.

Geometric series appear in loan repayments, drug levels after repeated doses, and as a yardstick for the tests below.

## Tests for convergence

Most series cannot be summed exactly, but we can often decide whether they converge. Here are the standard tools, for series with positive terms first.

**Integral test.** If `a_n = f(n)` where `f` is positive, continuous and decreasing, then `Σ a_n` and `∫ from 1 to infinity of f(x) dx` either both converge or both diverge. The partial sums and the area under the curve trap each other between rectangles. Applying it to `f(x) = 1/x^p` gives the **p-series** rule:

`Σ 1/n^p` converges if `p > 1` and diverges if `p ≤ 1`.

So `Σ 1/n^2` converges (Euler showed in the eighteenth century that its sum is `π^2/6`), while `Σ 1/√n` diverges.

**Comparison test.** If `0 ≤ a_n ≤ b_n` and `Σ b_n` converges, then `Σ a_n` converges. If `a_n ≥ b_n ≥ 0` and `Σ b_n` diverges, so does `Σ a_n`. For example `1/(n^2 + 1) < 1/n^2`, so `Σ 1/(n^2 + 1)` converges.

**Limit comparison test.** If `a_n, b_n > 0` and `a_n/b_n` tends to a positive finite number, the two series behave the same. This handles messy terms: `(2n + 3)/(n^3 - n + 5)` behaves like `2/n^2` for large `n`, so the series converges.

**Ratio test.** Compute `L = lim |a_(n+1)/a_n|`. If `L < 1` the series converges (it eventually behaves like a geometric series with ratio below 1); if `L > 1` it diverges; if `L = 1` the test says nothing. The ratio test is ideal for factorials and powers. For `Σ 3^n/n!` the ratio is `3/(n + 1) -> 0`, so the series converges.

**Root test.** Compute `L = lim |a_n|^(1/n)`, with the same conclusions as the ratio test.

**Series with signs.** A series converges **absolutely** if `Σ |a_n|` converges; absolute convergence implies ordinary convergence. A series that converges but not absolutely converges **conditionally**. The key example is the **alternating harmonic series**

`1 - 1/2 + 1/3 - 1/4 + ...`

which converges (its sum is `ln 2`), even though the harmonic series of absolute values diverges. The **alternating series test** says: if the terms alternate in sign, decrease in size and tend to zero, the series converges. It comes with a bonus: stopping after `N` terms gives an error no larger than the size of the first term left out.

A quick guide to choosing a test:

| Shape of the terms | Try |
|---|---|
| Terms do not tend to 0 | divergence test |
| `a r^n` | geometric series formula |
| `1/n^p`, or a rational function of `n` | p-series, comparison or limit comparison |
| Factorials or `c^n` | ratio test |
| Everything raised to the power `n` | root test |
| Alternating signs | alternating series test, then check absolute convergence |

## Power series

A **power series** centred at `a` is a series with a variable in it:

`Σ c_n (x - a)^n = c_0 + c_1 (x - a) + c_2 (x - a)^2 + ...`

For each value of `x` it is an ordinary series that may or may not converge. A key theorem says the set of `x` where it converges is always an interval centred at `a`. There is a **radius of convergence** `R` (possibly 0 or infinity) such that the series converges absolutely when `|x - a| < R` and diverges when `|x - a| > R`. At the two endpoints `x = a ± R` anything can happen, so they must be checked separately.

The ratio test usually finds `R`. For `Σ x^n/n`, the ratio of terms is `|x| n/(n + 1) -> |x|`, so `R = 1`. At `x = 1` the series is the harmonic series (diverges); at `x = -1` it is an alternating harmonic series (converges). The **interval of convergence** is `[-1, 1)`.

Inside its radius of convergence a power series behaves like a polynomial: it is continuous, and it can be differentiated and integrated term by term without changing `R`. Starting from the geometric series

`1/(1 - x) = 1 + x + x^2 + x^3 + ...` for `|x| < 1`,

replace `x` by `-x` and integrate term by term to get

`ln(1 + x) = x - x^2/2 + x^3/3 - x^4/4 + ...` for `-1 < x ≤ 1`.

(It also converges at `x = 1`, which gives the alternating harmonic sum `ln 2`.)

## Taylor series and the error of approximation

Which power series represents a given function `f`? If `f(x) = Σ c_n (x - a)^n`, differentiating `n` times and setting `x = a` gives `f^(n)(a) = n! c_n`. So the coefficients must be

`c_n = f^(n)(a) / n!`

The resulting series is the **Taylor series** of `f` at `a`. When `a = 0` it is also called a **Maclaurin series**. Cutting it off after the `(x - a)^n` term gives the **Taylor polynomial** `T_n(x)`, the polynomial of degree `n` that matches `f` and its first `n` derivatives at `a`. `T_1` is the tangent line; higher `T_n` hug the curve more closely.

The most important Maclaurin series:

| Function | Series | Valid for |
|---|---|---|
| `e^x` | `1 + x + x^2/2! + x^3/3! + ...` | all `x` |
| `sin x` | `x - x^3/3! + x^5/5! - ...` | all `x` |
| `cos x` | `1 - x^2/2! + x^4/4! - ...` | all `x` |
| `1/(1 - x)` | `1 + x + x^2 + ...` | `-1 < x < 1` |
| `ln(1 + x)` | `x - x^2/2 + x^3/3 - ...` | `-1 < x ≤ 1` |

New series come from old ones by substitution: replacing `x` by `-x^2` in the series for `e^x` gives `e^(-x^2) = 1 - x^2 + x^4/2 - ...`, which can be integrated term by term even though `e^(-x^2)` has no elementary antiderivative.

How good is an approximation? **Taylor's theorem** answers with a remainder formula. The error `R_n(x) = f(x) - T_n(x)` can be written (in Lagrange's form) as

`R_n(x) = f^(n+1)(c) (x - a)^(n+1) / (n + 1)!`

for some number `c` between `a` and `x`. We rarely know `c`, but if `|f^(n+1)| ≤ M` everywhere between `a` and `x`, we get the practical **error bound**

`|R_n(x)| ≤ M |x - a|^(n+1) / (n + 1)!`

The factorial in the denominator grows so fast that, for `e^x`, `sin x` and `cos x`, the error goes to zero for every `x` as `n` grows, which is why those series converge to the function everywhere. For alternating series such as `sin x` at a small positive `x`, the simpler alternating series bound (size of the first omitted term) also works.

## Worked examples

**Example 1: a bouncing ball.** A ball is dropped from 10 m. Each bounce reaches 0.6 of the previous height. What total distance does it travel?

1. It falls 10 m first.
2. Then it rises and falls 6 m, then 3.6 m, and so on. Each rebound height is counted twice (up and down).
3. The rebound heights form a geometric series `6 + 3.6 + 2.16 + ...` with `a = 6`, `r = 0.6`, sum `6/(1 - 0.6) = 15` m.
4. Total distance: `10 + 2 × 15 = 40` m.

**Example 2: the ratio test, then the sum.** Does `Σ n/2^n` (from `n = 1`) converge?

1. Ratio: `((n + 1)/2^(n+1)) / (n/2^n) = (n + 1)/(2n)`, which tends to `1/2`.
2. Since `1/2 < 1`, the series converges.
3. In fact its sum is 2, found by differentiating the geometric series term by term.

**Example 3: interval of convergence.** Find where `Σ (x - 2)^n / (n 3^n)` converges.

1. Ratio of consecutive terms in absolute value: `|x - 2| n / (3 (n + 1))`, which tends to `|x - 2|/3`.
2. Convergence when `|x - 2|/3 < 1`, that is `|x - 2| < 3`. Radius `R = 3`, centred at 2, so the open interval is `(-1, 5)`.
3. At `x = 5`: the series is `Σ 3^n/(n 3^n) = Σ 1/n`, the harmonic series, which diverges.
4. At `x = -1`: the series is `Σ (-3)^n/(n 3^n) = Σ (-1)^n/n`, which converges by the alternating series test.
5. Interval of convergence: `[-1, 5)`.

**Example 4: approximating `e^0.1` with an error bound.**

1. Degree-2 Taylor polynomial at 0: `T_2(x) = 1 + x + x^2/2`, so `T_2(0.1) = 1 + 0.1 + 0.005 = 1.105`.
2. Error bound: `|R_2| ≤ M (0.1)^3 / 3!`, where `M` bounds the third derivative `e^x` on `[0, 0.1]`. Since `e^0.1 < 1.2`, take `M = 1.2`.
3. Bound: `1.2 × 0.001 / 6 = 0.0002`.
4. Check: the true value is `e^0.1 ≈ 1.1051709`, so the actual error is about `0.000171`, inside the bound.

## Common mistakes

- Concluding that a series converges because its terms tend to zero. The harmonic series is the standing counterexample; the divergence test can only prove divergence.
- Using the geometric formula `a/(1 - r)` when `|r| ≥ 1`, or forgetting that `a` is the first term, not always 1.
- Treating a ratio test result of `L = 1` as "converges" or "diverges". It means the test failed; try another test.
- Forgetting to check the endpoints of an interval of convergence separately.
- Writing Taylor coefficients as `f^(n)(a)` without dividing by `n!`.
- Assuming a Taylor polynomial is accurate far from its centre. The error bound grows with `|x - a|`.

## Key terms

- **Sequence**: an ordered infinite list of numbers `a_1, a_2, a_3, ...`.
- **Series**: the sum of the terms of a sequence, defined as the limit of its partial sums.
- **Geometric series**: `a + ar + ar^2 + ...`, with sum `a/(1 - r)` when `|r| < 1`.
- **Harmonic series**: `Σ 1/n`, which diverges.
- **p-series**: `Σ 1/n^p`, convergent exactly when `p > 1`.
- **Absolute convergence**: convergence of `Σ |a_n|`; it implies convergence of `Σ a_n`.
- **Conditional convergence**: convergence of `Σ a_n` without absolute convergence.
- **Power series**: a series `Σ c_n (x - a)^n` in powers of `x - a`.
- **Radius of convergence**: the `R` such that a power series converges for `|x - a| < R` and diverges for `|x - a| > R`.
- **Taylor series**: the power series `Σ f^(n)(a) (x - a)^n / n!` of a function at `a`.
- **Taylor remainder**: the error `f(x) - T_n(x)` of a Taylor polynomial, bounded by `M |x - a|^(n+1)/(n + 1)!`.

## Check yourself

1. Find the sum of `3 + 1 + 1/3 + 1/9 + ...`.
Answer: Geometric with `a = 3`, `r = 1/3`: `3/(1 - 1/3) = 9/2 = 4.5`.

2. Write `0.454545...` as a fraction.
Answer: `(45/100)/(1 - 1/100) = 45/99 = 5/11`.

3. Does `Σ n/(n + 1)` converge?
Answer: No. Its terms tend to 1, not 0, so it diverges by the divergence test.

4. Does `Σ 1/(n^2 + 1)` converge?
Answer: Yes, by comparison with the convergent series `Σ 1/n^2`, since `1/(n^2 + 1) < 1/n^2`.

5. Find the radius of convergence of `Σ x^n/n!` and of `Σ n! x^n`.
Answer: For `Σ x^n/n!` the ratio is `|x|/(n + 1) -> 0` for every `x`, so `R` is infinite. For `Σ n! x^n` the ratio is `(n + 1)|x|`, which grows without bound unless `x = 0`, so `R = 0`.

6. Use the degree-3 Taylor polynomial of `ln(1 + x)` to estimate `ln 1.1`, and bound the error.
Answer: `0.1 - 0.01/2 + 0.001/3 ≈ 0.0953333`. The series alternates with shrinking terms, so the error is at most the next term, `0.1^4/4 = 0.000025`. (The true value is about `0.0953102`.)

7. How many terms of `1 - 1/2 + 1/3 - 1/4 + ...` are needed to be sure the partial sum is within 0.01 of `ln 2`?
Answer: The error after `N` terms is at most `1/(N + 1)`. We need `1/(N + 1) ≤ 0.01`, so `N = 99` terms. This series converges very slowly.

## Sources and further reading
- [Matt Boelkins, Active Calculus](https://activecalculus.org): chapter 8 on sequences, geometric series, series of real numbers, alternating series, Taylor polynomials and power series.
- [MIT OpenCourseWare](https://ocw.mit.edu): single variable calculus (18.01), especially the unit on infinite series and Taylor series.
- [English Wikipedia](https://en.wikipedia.org): articles "Series (mathematics)", "Geometric series", "Convergence tests", "Radius of convergence", "Taylor's theorem" and "Basel problem".
- [ProofWiki](https://proofwiki.org): proofs of the sum of a geometric series, the divergence of the harmonic series, the ratio test and Taylor's theorem.
