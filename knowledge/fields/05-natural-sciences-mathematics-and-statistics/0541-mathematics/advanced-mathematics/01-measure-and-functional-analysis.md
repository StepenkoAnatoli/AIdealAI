---
title: Measure theory and functional analysis
subject: 0541/advanced-mathematics
order: 1
levels: [7, 8]
sources: [proofwiki, wikipedia-en, wikibooks, arxiv]
further_reading: [nlab]
---
# Measure theory and functional analysis

Measure theory makes "size" precise for very general sets and builds an integral that behaves well under limits. Functional analysis treats functions as points in infinite-dimensional vector spaces and studies the linear maps between them. Together they are the working language of modern analysis, probability, partial differential equations and quantum mechanics. This lesson assumes the real analysis lesson (Riemann integral, uniform convergence) and linear algebra with inner products. It covers Lebesgue measure and integration, the convergence theorems, `L^p` spaces, Banach and Hilbert spaces with their four cornerstone theorems, the two big applications, and what research in the area looks like.

## Why measure theory?

The Riemann integral has three defects that matter in practice.

1. **Limits.** Enumerate the rationals in `[0, 1]` as `q_1, q_2, ...` and let `f_n` be 1 at `q_1, ..., q_n` and 0 elsewhere. Each `f_n` is Riemann integrable with integral 0, the sequence increases, but its limit, the Dirichlet function, is not Riemann integrable at all. A good integral should allow `∫ lim f_n = lim ∫ f_n` under mild conditions.
2. **Completeness.** The space of Riemann-integrable functions with distance `∫|f - g|` is not complete: Cauchy sequences can fail to converge inside the space. Analysis needs complete spaces, just as it needs `R` rather than `Q`.
3. **Probability.** "Pick a point uniformly at random in `[0, 1]`; what is the probability it is rational?" needs a notion of size for sets far wilder than intervals.

Henri Lebesgue's 1902 thesis *Intégrale, longueur, aire* answered all three. His idea was to slice the range rather than the domain: instead of asking where `x` lies, ask for the size of the set where `f(x)` lies between `y` and `y + dy`. That requires a theory of size for such sets, which is measure theory.

## Measures and Lebesgue measure

A **σ-algebra** on a set `X` is a collection `F` of subsets containing `X`, closed under complements and countable unions. A **measure** is a function `μ: F → [0, ∞]` with `μ(∅) = 0` that is **countably additive**: for disjoint `A_1, A_2, ...`, `μ(∪ A_i) = Σ μ(A_i)`. The triple `(X, F, μ)` is a **measure space**.

**Lebesgue measure** on `R` extends length. Define the **outer measure** of any set `A` as the infimum of `Σ (b_i - a_i)` over countable covers of `A` by intervals `(a_i, b_i)`. Constantin Carathéodory's criterion (1914) picks out the measurable sets, those that split every other set additively, and on them outer measure is countably additive. These sets form a σ-algebra containing every open set, hence all **Borel sets**.

Some consequences:

- Every countable set has measure 0. Cover `q_n` by an interval of length `ε/2^n`; the total length is `ε`, for any `ε > 0`. So `Q` has measure 0, and a "random" real is irrational with probability 1.
- The **Cantor set** is uncountable yet has measure 0: the removed intervals have total length `1/3 + 2/9 + 4/27 + ... = 1`.
- A property holds **almost everywhere** (a.e.) if it fails only on a set of measure 0.

Not every set is measurable. Giuseppe Vitali (1905) used the axiom of choice to pick one point from each class of the relation `x - y ∈ Q` in `[0, 1]`; countably many rational translates of this set would tile an interval, which is impossible for any value of its measure. The dependence on choice is real: Robert Solovay (1970) built a model of set theory without full choice, assuming an inaccessible cardinal, in which every set of reals is Lebesgue measurable. Working analysts simply restrict attention to measurable sets.

## The Lebesgue integral

A function `f: X → R` is **measurable** if `{x : f(x) > a}` is measurable for every `a`. Sums, products, limits and suprema of sequences of measurable functions are measurable, so the class is very stable.

The integral is built in three steps.

1. **Simple functions** `s = Σ c_i 1_(A_i)` (finitely many values on measurable sets): `∫ s dμ = Σ c_i μ(A_i)`.
2. **Non-negative** measurable `f`: `∫ f dμ = sup{∫ s dμ : 0 ≤ s ≤ f, s simple}`, possibly `∞`.
3. **General** `f`: write `f = f⁺ - f⁻` and set `∫ f = ∫ f⁺ - ∫ f⁻` when `∫ |f| < ∞`; such `f` is **integrable**.

The Dirichlet function equals 0 except on `Q`, a null set, so its integral is 0. Lebesgue's criterion says a bounded function on `[a, b]` is Riemann integrable exactly when its discontinuities form a null set, and then the two integrals agree. So nothing is lost and much is gained. (Improper Riemann integrals that converge only conditionally, like `∫_0^∞ sin x / x dx`, are the one exception: the Lebesgue integral requires absolute integrability.)

## The convergence theorems

These are the reason the Lebesgue integral is used everywhere.

- **Monotone convergence theorem** (Beppo Levi): if `0 ≤ f_1 ≤ f_2 ≤ ...` and `f_n → f` pointwise, then `∫ f_n → ∫ f`.
- **Fatou's lemma**: for `f_n ≥ 0`, `∫ liminf f_n ≤ liminf ∫ f_n`. Mass can escape in the limit, never appear.
- **Dominated convergence theorem** (Lebesgue): if `f_n → f` a.e. and `|f_n| ≤ g` for one integrable `g`, then `∫ f_n → ∫ f`.
- **Fubini–Tonelli**: for product measures, iterated integrals may be swapped if `f ≥ 0` (Tonelli) or `∫∫ |f| < ∞` (Fubini).

Dominated convergence replaces the uniform convergence needed for Riemann integrals by a single integrable bound. It justifies differentiating under the integral sign, exchanging sums with integrals, and most limit arguments in probability.

## `L^p` spaces

For `1 ≤ p < ∞`, `L^p(μ)` consists of measurable `f` with `‖f‖_p = (∫ |f|^p dμ)^(1/p) < ∞`, where functions equal a.e. are identified (otherwise `‖f‖_p = 0` would not force `f = 0`). `L^∞` uses the essential supremum. Key facts:

- **Hölder's inequality**: `∫ |fg| ≤ ‖f‖_p ‖g‖_q` when `1/p + 1/q = 1`; for `p = q = 2` it is Cauchy–Schwarz.
- **Minkowski's inequality**: `‖f + g‖_p ≤ ‖f‖_p + ‖g‖_p`, so `‖·‖_p` is a norm.
- **Riesz–Fischer theorem** (Frigyes Riesz and Ernst Fischer, 1907): `L^p` is **complete**. This fixes defect 2.
- **Duality**: for `1 < p < ∞`, every bounded linear functional on `L^p` is `f ↦ ∫ fg` for a unique `g ∈ L^q` (also for `p = 1` on σ-finite spaces, but not for `p = ∞`).
- On `[0, 1]`, larger `p` is more restrictive: `L^2 ⊂ L^1`. The function `x^(-1/2)` is in `L^1` (integral 2) but not in `L^2` (`∫ 1/x` diverges). On `R` there is no inclusion either way.

## Banach and Hilbert spaces

A **Banach space** is a complete normed vector space: `L^p`, the continuous functions on `[0, 1]` with the sup norm, sequence spaces `ℓ^p`. Stefan Banach's 1932 book *Théorie des opérations linéaires* made the abstract theory standard. A **Hilbert space** is a Banach space whose norm comes from an inner product, `‖f‖² = ⟨f, f⟩`; `L^2` and `ℓ^2` are the main examples, building on David Hilbert's work on integral equations in the 1900s.

Hilbert spaces behave almost like `R^n`:

- **Projection theorem**: every closed subspace `M` has an orthogonal complement, and each `f` splits uniquely as `m + m⊥`; `m` is the closest point of `M` to `f`. This is least squares in infinite dimensions.
- **Orthonormal bases**: every `f` equals `Σ ⟨f, e_n⟩ e_n`, with **Parseval's identity** `‖f‖² = Σ |⟨f, e_n⟩|²`. The functions `e^(inx)/√(2π)` form such a basis of `L^2(-π, π)`, which puts Fourier series on a rigorous footing.
- **Riesz representation**: every bounded linear functional is `f ↦ ⟨f, g⟩` for a unique `g`.

Four theorems hold in every Banach space and are the backbone of the subject:

| Theorem | Statement in brief | Typical use |
|---|---|---|
| Hahn–Banach (Hahn 1927, Banach 1929) | bounded functionals on a subspace extend to the whole space without increasing norm | enough functionals to separate points; convex separation |
| Uniform boundedness (Banach–Steinhaus 1927) | pointwise bounded families of bounded operators are uniformly bounded | existence of continuous functions whose Fourier series diverge at a point |
| Open mapping | a bounded linear surjection between Banach spaces maps open sets to open sets | bounded inverses; stability of solutions |
| Closed graph | a linear map with closed graph is bounded | checking continuity of solution operators |

The last three rest on the Baire category theorem, and all use completeness essentially. For operators, the **spectral theorem** says a compact self-adjoint operator on a Hilbert space has an orthonormal basis of eigenvectors with eigenvalues tending to 0, the infinite-dimensional version of diagonalising a symmetric matrix; general self-adjoint operators are diagonalised by a projection-valued measure.

## Uses in probability and quantum mechanics

**Probability.** Andrey Kolmogorov's 1933 *Grundbegriffe der Wahrscheinlichkeitsrechnung* founded probability on measure theory: a probability space is a measure space with `P(Ω) = 1`, events are measurable sets, random variables are measurable functions, and expectation is the integral `E[X] = ∫ X dP`. A density is a **Radon–Nikodym derivative** `dP/dλ`, and conditional expectation is an orthogonal projection in `L^2` (and a Radon–Nikodym derivative in general). The strong law of large numbers is an almost-everywhere statement, Brownian motion is a measure on a space of continuous paths (Norbert Wiener, 1923), and modern machine-learning theory uses `L^2` and reproducing-kernel Hilbert spaces throughout. A long-running foundational debate concerns countable additivity: Bruno de Finetti argued that only finite additivity is justified for degrees of belief, while the Kolmogorov framework assumes countable additivity because it makes limit theorems work. Most practitioners accept Kolmogorov's axioms, but the debate continues in philosophy of probability.

**Quantum mechanics.** John von Neumann's 1932 *Mathematische Grundlagen der Quantenmechanik* set out the standard formulation. A pure state is a unit vector `ψ` in a separable Hilbert space such as `L^2(R)`; `|ψ(x)|²` is a probability density (the Born rule). Observables are self-adjoint operators, measurement outcomes lie in the spectrum, and the spectral theorem supplies their probabilities. Time evolution is a unitary group `e^(-iHt/ħ)`; Stone's theorem says every strongly continuous one-parameter unitary group arises this way from a self-adjoint `H`. Position `(xψ)(x) = xψ(x)` and momentum `-iħ ψ'` are **unbounded** and defined only on a dense subspace, and Worked example 3 shows that this is unavoidable.

## Open problems and doctoral research

- **Invariant subspace problem.** Does every bounded operator on a separable infinite-dimensional Hilbert space have a closed invariant subspace other than `{0}` and the whole space? Per Enflo built a counterexample on a Banach space (announced in the 1970s, published 1987), and Charles Read found one on `ℓ^1` in the 1980s. The Hilbert-space case is open; preprints posted in 2023 claiming a solution have not, as of writing, been accepted by the community.
- **Recently settled.** The Kadison–Singer problem (1959) was solved by Adam Marcus, Daniel Spielman and Nikhil Srivastava (arXiv 2013, published 2015) using polynomials from graph theory. The Connes embedding problem in operator algebras was shown to have a negative answer by the complexity-theory result MIP* = RE (Ji, Natarajan, Vidick, Wright and Yuen, arXiv 2020). In harmonic analysis, Hong Wang and Joshua Zahl posted a proof of the Kakeya set conjecture in three dimensions in 2025, an analysis problem about how small a set can be that contains a unit segment in every direction.

What does a doctoral student actually do? Typical areas are harmonic analysis (Fourier restriction, Kakeya-type and decoupling estimates), operator algebras and noncommutative geometry, Banach-space geometry, spectral theory of Schrödinger operators, and analysis of PDEs, where `L^p` and Sobolev-space estimates are the daily tools. The methods are proofs, usually sharp inequalities: one finds the right function space, proves an a priori estimate, then uses compactness or a fixed-point theorem. Questions come from reading recent arXiv preprints in math.FA, math.CA and math.OA, asking whether a known estimate is sharp, whether it extends to a new geometry or operator, and testing conjectures numerically or on finite-dimensional models before attempting a proof.

## Worked examples

**Example 1: why domination is needed.** Let `f_n = n · 1_(0, 1/n)` on `[0, 1]`.

1. For each `x > 0`, `f_n(x) = 0` once `n > 1/x`, so `f_n → 0` pointwise (and `f_n(0) = 0`).
2. `∫ f_n = n × (1/n) = 1` for every `n`, so `lim ∫ f_n = 1 ≠ 0 = ∫ lim f_n`.
3. Fatou gives only `0 ≤ 1`, consistent with mass escaping.
4. No integrable `g` dominates all `f_n`: on `(1/(n+1), 1/n]` we have `sup_k f_k ≥ n ≥ 1/x - 1`, and `∫_0^1 (1/x - 1) dx` diverges. So dominated convergence does not apply, and the conclusion fails.

**Example 2: Parseval gives `Σ 1/n² = π²/6`.** Take `f(x) = x` on `(-π, π)` and expand in `sin(nx)`.

1. The Fourier sine coefficients `b_n = (1/π) ∫ x sin(nx) dx = 2(-1)^(n+1)/n`; cosine coefficients vanish because `f` is odd.
2. Parseval in this normalisation: `(1/π) ∫ f² dx = Σ b_n²`.
3. Left side: `(1/π) × 2π³/3 = 2π²/3`. Right side: `Σ 4/n²`.
4. Hence `Σ 1/n² = π²/6`, Euler's sum, obtained as a Pythagorean theorem in `L^2`.

**Example 3: the canonical commutation relation needs infinite dimensions.** Suppose `n × n` matrices satisfy `AB - BA = I`.

1. Take traces: `tr(AB) = tr(BA)`, so the left side has trace 0.
2. The right side has trace `n ≠ 0`. Contradiction, so no such matrices exist.
3. Quantum mechanics needs `[x, p] = iħ I`, so it must use infinite-dimensional spaces. A further theorem (Wintner and Wielandt, 1940s) shows that even bounded operators on a Banach space cannot satisfy it, which forces at least one of `x`, `p` to be unbounded, as they are.

## Common mistakes

- Saying a measure-zero set is empty or countable. The Cantor set is uncountable with measure 0.
- Swapping limit and integral without checking monotonicity or domination (Example 1).
- Forgetting that `L^p` elements are equivalence classes, so "the value of `f` at a point" is meaningless.
- Assuming `L^2 ⊂ L^1` on `R`. It holds only on finite measure spaces.
- Treating unbounded operators like matrices: domains matter, and "symmetric" is weaker than "self-adjoint".
- Believing every subset of `R` has a length. Vitali's set shows otherwise, given the axiom of choice.

## Key terms

- **σ-algebra**: a family of sets closed under complements and countable unions.
- **Measure**: a countably additive, non-negative set function.
- **Lebesgue measure**: the measure on `R^n` extending length, area and volume.
- **Almost everywhere**: except on a set of measure zero.
- **Dominated convergence theorem**: integrals of an a.e. convergent sequence converge if one integrable function bounds them all.
- **`L^p` space**: functions with integrable `p`th power of absolute value, modulo a.e. equality.
- **Banach space**: a complete normed vector space.
- **Hilbert space**: a complete inner-product space.
- **Bounded operator**: a linear map with `‖Tx‖ ≤ C‖x‖`, equivalently a continuous one.
- **Spectral theorem**: diagonalisation of self-adjoint operators by eigenvectors or a projection-valued measure.
- **Radon–Nikodym derivative**: the density of one measure with respect to another.

## Check yourself

1. Why does the set of rationals in `[0, 1]` have Lebesgue measure 0?
Answer: It is countable; covering the `n`th rational by an interval of length `ε/2^n` gives total length `ε`, for every `ε > 0`.

2. State the dominated convergence theorem.
Answer: If `f_n → f` almost everywhere and `|f_n| ≤ g` with `g` integrable, then `f` is integrable and `∫ f_n → ∫ f`.

3. Is `f(x) = 1/x` on `[1, ∞)` in `L^1`? In `L^2`?
Answer: Not in `L^1` (`∫ 1/x` diverges); in `L^2`, since `∫_1^∞ 1/x² dx = 1`.

4. What property distinguishes a Hilbert space from a general Banach space?
Answer: Its norm comes from an inner product, equivalently it satisfies the parallelogram law, which gives orthogonal projections and orthonormal bases.

5. What does the projection theorem say about finding the best approximation of `f` from a closed subspace `M` of a Hilbert space?
Answer: There is a unique closest point `m` in `M`, characterised by `f - m` being orthogonal to every vector of `M`: least squares in infinite dimensions.

6. In Kolmogorov's framework, what is the expectation of a random variable?
Answer: Its Lebesgue integral with respect to the probability measure, `E[X] = ∫ X dP`.

7. Is the invariant subspace problem solved for separable Hilbert spaces?
Answer: No, it is open; counterexamples exist for some Banach spaces, and recent claimed proofs for Hilbert spaces have not been accepted.

## Sources and further reading
- [ProofWiki](https://proofwiki.org): proofs of the monotone and dominated convergence theorems, Hölder's inequality, the Riesz–Fischer theorem and the Hahn–Banach theorem.
- [English Wikipedia](https://en.wikipedia.org): "Lebesgue integration", "Vitali set", "Lp space", "Hilbert space", "Invariant subspace problem" and "Mathematical formulation of quantum mechanics".
- [Wikibooks](https://en.wikibooks.org): the books on measure theory and functional analysis for exercises (check each chapter's quality).
- [arXiv preprints](https://arxiv.org): "Interlacing families II: Mixed characteristic polynomials and the Kadison–Singer problem" (arXiv:1306.3969), "MIP* = RE" (arXiv:2001.04383) and Wang and Zahl's Kakeya paper (arXiv:2502.17655); check each paper's licence before reuse.
- [nLab](https://ncatlab.org): pages on measure, Banach and Hilbert spaces and operator algebras from a structural viewpoint (link only).
