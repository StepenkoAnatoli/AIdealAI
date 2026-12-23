---
title: Analytic and algebraic number theory
subject: 0541/number-theory
order: 2
levels: [7, 8]
sources: [proofwiki, wikipedia-en, arxiv, wikibooks]
further_reading: [nlab]
---
# Analytic and algebraic number theory

The first number theory lesson worked with whole numbers directly: divisibility, primes, congruences. Modern number theory gets its power from two detours. **Analytic** number theory studies primes through functions of a complex variable, above all the Riemann zeta function. **Algebraic** number theory enlarges the integers to rings such as `Z[i]` or `Z[√-5]`, where unique factorisation can fail and is rescued by ideals. The two meet in the theory of elliptic curves and modular forms, the setting of the proof of Fermat's Last Theorem. This lesson assumes complex analysis, the Galois theory lesson and the first number theory lesson, and ends with open problems and what doctoral research looks like.

## The zeta function and Euler's product

For real `s > 1`, define `ζ(s) = Σ_(n≥1) 1/n^s = 1 + 1/2^s + 1/3^s + ...`. In the 1730s Leonhard Euler found `ζ(2) = π²/6` and, in 1737, the identity that makes `ζ` a tool for primes:

`ζ(s) = Π_(p prime) 1/(1 - p^(-s))`.

Why it holds: expand each factor as a geometric series `1 + p^(-s) + p^(-2s) + ...` and multiply over all primes. Each term of the product is `1/n^s` for some `n`, and by unique factorisation every `n` appears exactly once. The Euler product is the fundamental theorem of arithmetic written analytically.

Two quick consequences:

- As `s → 1⁺`, `ζ(s) → ∞` because the harmonic series diverges. A finite product of factors `1/(1 - 1/p)` would stay finite, so there are infinitely many primes.
- Taking logarithms, `Σ_p 1/p` diverges, and more precisely `Σ_(p≤x) 1/p = ln ln x + M + o(1)` with `M ≈ 0.2615` (Franz Mertens, 1874). For `x = 10^6` the sum is about 2.8873, against `ln ln 10^6 + 0.2615 ≈ 2.8873`.

Peter Gustav Lejeune Dirichlet adapted the idea in 1837, using **L-functions** `L(s, χ) = Σ χ(n)/n^s` built from characters `χ` of `(Z/qZ)^×`, to prove that every arithmetic progression `a, a + q, a + 2q, ...` with `gcd(a, q) = 1` contains infinitely many primes. L-functions have been central ever since.

## Riemann's 1859 paper and the prime number theorem

Let `π(x)` count primes up to `x`. Gauss and Legendre had guessed around 1800 that `π(x)` is close to `x/ln x`, or better to the logarithmic integral `li(x) = ∫_0^x dt/ln t`. In the 1850s Pafnuty Chebyshev proved that `π(x)` lies between constant multiples of `x/ln x`, but not that the ratio tends to 1.

Bernhard Riemann's only paper on number theory, "On the number of primes less than a given magnitude" (1859), treated `ζ(s)` as a function of a complex variable `s = σ + it`. He showed that:

- `ζ` extends to a meromorphic function on all of `C`, with a single simple pole at `s = 1`;
- it satisfies a **functional equation** relating `ζ(s)` to `ζ(1 - s)`, so it is symmetric about the **critical line** `σ = 1/2`;
- it has **trivial zeros** at `-2, -4, -6, ...` and all other (**non-trivial**) zeros lie in the **critical strip** `0 < σ < 1`;
- an **explicit formula** expresses prime counts exactly as a main term minus a sum over the non-trivial zeros `ρ`. Roughly, each zero contributes an oscillating term of size `x^(Re ρ)`.

So the error in prime counting is controlled by how far right the zeros can lie. Jacques Hadamard and Charles de la Vallée Poussin, independently in 1896, proved that `ζ` has no zeros on the line `σ = 1`, and deduced the **prime number theorem**:

`π(x) ~ x / ln x`, that is, `π(x) ln x / x → 1`.

Atle Selberg and Paul Erdős found proofs avoiding complex analysis around 1948–1949, which settled a methodological question but did not displace the analytic approach, which gives better error terms.

## The Riemann hypothesis

The **Riemann hypothesis** (RH) states that every non-trivial zero of `ζ` has real part exactly `1/2`. The first lies at about `1/2 + 14.1347i`.

What is known:

- G. H. Hardy proved in 1914 that infinitely many zeros lie on the critical line; later work shows a positive proportion do.
- Large-scale computation has found no counterexample: David Platt and Timothy Trudgian (2021) verified that all zeros with imaginary part up to `3 × 10^12` lie on the line.
- Zero-free regions slightly to the left of `σ = 1` are known, which is what gives the error term in the prime number theorem.

Why it matters: Helge von Koch showed in 1901 that RH is equivalent to `π(x) = li(x) + O(√x ln x)`, the best error one could hope for. Hundreds of published results are proved "assuming RH", and the **generalised Riemann hypothesis** for Dirichlet L-functions would sharpen results on primes in progressions and the speed of algorithms such as primality tests. RH is one of the Clay Mathematics Institute's Millennium Prize Problems. A striking empirical link, found in the 1970s, is that the spacing of zeros statistically matches eigenvalues of large random Hermitian matrices, suggesting (unproved) a spectral interpretation.

## Algebraic integers and the failure of unique factorisation

An **algebraic integer** is a root of a monic polynomial with integer coefficients, such as `√2`, `i` or `(1 + √5)/2`. In a **number field** `K` (a finite extension of `Q`), the algebraic integers form a ring `O_K`, the **ring of integers**, which plays the role of `Z`. For `K = Q(i)` it is the Gaussian integers `Z[i]`; for `K = Q(√-5)` it is `Z[√-5]`.

These rings have units and irreducible elements, but factorisation into irreducibles need not be unique. In `Z[√-5]`,

`6 = 2 × 3 = (1 + √-5)(1 - √-5)`,

and Worked example 2 shows these are genuinely different. Historically this mattered: in 1847 Gabriel Lamé presented a proof of Fermat's Last Theorem that silently assumed unique factorisation in rings generated by roots of unity, which fails in general. Ernst Kummer had already introduced "ideal numbers" to repair factorisation in such rings, and proved Fermat's theorem for all "regular" primes. Richard Dedekind turned ideal numbers into **ideals** in the 1870s.

**Dedekind's theorem**: in `O_K`, every non-zero ideal factors uniquely as a product of prime ideals. Unique factorisation returns, for ideals rather than numbers. The failure of the numbers themselves is measured by the **ideal class group**, the group of ideals modulo principal ideals (those generated by one element). It is always finite, and its order is the **class number** `h_K`; `h_K = 1` exactly when `O_K` has unique factorisation. For `Q(√-5)`, `h = 2`.

Which imaginary quadratic fields have class number 1? Gauss conjectured the answer: `Q(√-d)` for `d = 1, 2, 3, 7, 11, 19, 43, 67, 163`. Kurt Heegner gave a proof in 1952 that was at first doubted; Alan Baker and Harold Stark gave accepted proofs in 1966–1967, and Heegner's argument was later recognised as essentially correct. Whether infinitely many real quadratic fields have class number 1 is still open.

## Elliptic curves and Fermat's Last Theorem

An **elliptic curve** over `Q` is a smooth curve `y² = x³ + ax + b`; its rational points, plus a point at infinity, form an abelian group under the chord-and-tangent rule (described in the cryptography lesson).

- **Mordell's theorem** (Louis Mordell, 1922): the group `E(Q)` is finitely generated, so `E(Q) ≅ Z^r ⊕ T` with `T` finite. The number `r` is the **rank**.
- **Mazur's theorem** (Barry Mazur, 1977): `T` is one of exactly 15 groups: `Z/n` for `n = 1, ..., 10, 12`, or `Z/2 × Z/2n` for `n = 1, ..., 4`.
- The rank is mysterious. There is no proven algorithm to compute it in all cases. The **Birch and Swinnerton-Dyer conjecture** (from computer experiments in the early 1960s) predicts that `r` equals the order of vanishing at `s = 1` of the curve's L-function `L(E, s)`. It is a Millennium Prize Problem; by work of Gross–Zagier and Kolyvagin in the 1980s it is known when that order is 0 or 1.

For curves of higher genus the picture changes: Gerd Faltings proved in 1983 (the Mordell conjecture) that a curve of genus at least 2 has only finitely many rational points.

**Fermat's Last Theorem, in outline.** The claim is that `a^n + b^n = c^n` has no solutions in positive integers for `n ≥ 3`; it suffices to treat `n = 4` (Fermat himself) and odd primes `p`.

1. **Frey's idea (mid-1980s).** From a hypothetical solution `a^p + b^p = c^p`, Gerhard Frey considered the curve `y² = x(x - a^p)(x + b^p)`. Its discriminant is essentially a perfect `p`th power, which makes the curve too strange to exist.
2. **Ribet's theorem (1986).** Building on a conjecture of Jean-Pierre Serre, Ken Ribet proved that if the Frey curve were **modular** (its L-function coming from a modular form, a highly symmetric function on the upper half-plane), it would correspond to a modular form of weight 2 and level 2, and there are none. So the Frey curve cannot be modular.
3. **Wiles (1995).** Andrew Wiles proved that every **semistable** elliptic curve over `Q` is modular; the Frey curve is semistable. A gap in his 1993 announcement was closed with Richard Taylor, and both papers appeared in the *Annals of Mathematics* in 1995. Contradiction: no solution exists.
4. **Full modularity** for all elliptic curves over `Q` was completed by Breuil, Conrad, Diamond and Taylor (2001).

The method, comparing Galois representations attached to curves with those attached to modular forms, is a proved case of the Langlands program and the main engine of the field today.

## Open problems and doctoral research

Beyond RH and BSD:

- **Twin primes and Goldbach** (see the first lesson): sieve methods with ideas of Zhang and Maynard give bounded gaps, but the parity problem blocks the full conjectures.
- **The abc conjecture** (Masser and Oesterlé, 1985): for coprime `a + b = c`, `c` is rarely much larger than the product of the distinct primes dividing `abc`. It would imply many results at once. Shinichi Mochizuki announced a proof in 2012, published in 2021 in a journal he edits; Peter Scholze and Jakob Stix argued in 2018 that a key step fails, and most number theorists do not regard the conjecture as proved. Fairly stated, the community and Mochizuki's school disagree.
- **Class groups**: the Cohen–Lenstra heuristics (1980s) predict how often a given group appears as a class group; they are mostly unproved.
- **Ranks of elliptic curves**: whether ranks are unbounded is debated, with heuristic models on both sides. Bhargava and Shankar proved in the 2010s that the average rank is bounded.
- **The Langlands program** in general, including modularity over other number fields.

A doctoral student typically chooses between analytic methods (sieves, exponential sums, L-function moments, often aiming to improve an exponent in an estimate) and algebraic or arithmetic-geometric methods (Galois representations, modular forms, Iwasawa theory, `p`-adic analysis). Computation is part of daily work: PARI/GP, SageMath and Magma compute class groups, elliptic-curve ranks and zeros of L-functions, and the open **LMFDB** (L-functions and Modular Forms Database) tabulates millions of objects whose patterns suggest conjectures. Good questions often come from noticing an unexplained pattern in such data, from asking whether a technique proved for `Q` extends to other number fields or function fields, or from sharpening a constant in a known theorem. Results are proofs, though large verified computations, such as Platt and Trudgian's, are themselves publishable.

## Worked examples

**Example 1: how good is the prime number theorem at `x = 10^6`?**

1. Exact count: `π(10^6) = 78,498`.
2. `x/ln x = 10^6 / 13.8155... ≈ 72,382`, an underestimate by about 6,116, or 7.8%.
3. `li(10^6) ≈ 78,628`, an overestimate by about 130, or 0.17%.
4. Von Koch's bound under RH has size about `√x ln x ≈ 1000 × 13.8 ≈ 13,800`; the actual error of 130 is well within it. The lesson: `li(x)` is the right main term, and the zeros control the rest.

**Example 2: non-unique factorisation in `Z[√-5]`.** Use the norm `N(a + b√-5) = a² + 5b²`, which is multiplicative.

1. `N(2) = 4`, `N(3) = 9`, `N(1 ± √-5) = 6`.
2. If `2 = xy` with neither a unit, then `N(x) = N(y) = 2`. But `a² + 5b² = 2` has no integer solutions. So 2 is irreducible. Similarly `a² + 5b² = 3` has no solutions, so 3 is irreducible, and `1 ± √-5` (norm 6) would need factors of norms 2 and 3, so they are irreducible too.
3. The units are `±1` (norm 1), so 2 is not a unit multiple of `1 ± √-5`. The two factorisations of 6 are genuinely different.
4. Ideals repair it: with `P = (2, 1 + √-5)`, `Q = (3, 1 + √-5)`, `Q' = (3, 1 - √-5)`, one has `(2) = P²`, `(3) = QQ'`, `(1 + √-5) = PQ`, `(1 - √-5) = PQ'`, and both factorisations of `(6)` become `P² Q Q'`.

**Example 3: a new rational point on `y² = x³ - 2`.** The point `P = (3, 5)` lies on the curve since `27 - 2 = 25`.

1. Tangent slope: `λ = 3x²/(2y) = 27/10`.
2. `x(2P) = λ² - 2x = 729/100 - 6 = 129/100`.
3. `y(2P) = λ(x - x(2P)) - y = (27/10)(171/100) - 5 = 4617/1000 - 5 = -383/1000`.
4. Check: `(129/100)³ - 2 = 146,689/1,000,000 = (383/1000)²`. It lies on the curve. By the Nagell–Lutz theorem, points of finite order on this curve have integer coordinates; `2P` does not, so `P` has infinite order and the curve has rank at least 1.

## Common mistakes

- Reading `π(x) ~ x/ln x` as "`π(x) - x/ln x` is small". Only the ratio tends to 1; the difference grows without bound.
- Thinking numerical verification of trillions of zeros proves RH. Some number-theoretic conjectures fail only at enormous values.
- Assuming every ring of integers has unique factorisation, as Lamé did.
- Confusing irreducible and prime elements: in `Z[√-5]`, 2 is irreducible but not prime, since it divides `(1 + √-5)(1 - √-5)` without dividing either factor.
- Saying Wiles proved Fermat's Last Theorem "directly". He proved a modularity theorem, which with Ribet's theorem implies it.

## Key terms

- **Riemann zeta function**: `Σ 1/n^s`, continued meromorphically to `C`.
- **Euler product**: `ζ(s) = Π_p (1 - p^(-s))^(-1)`, expressing unique factorisation.
- **Prime number theorem**: `π(x) ~ x/ln x`.
- **Riemann hypothesis**: all non-trivial zeros of `ζ` have real part `1/2`.
- **L-function**: a Dirichlet series with an Euler product, attached to a character, curve or modular form.
- **Number field**: a finite extension of `Q`.
- **Ring of integers `O_K`**: the algebraic integers in a number field.
- **Class number**: the order of the ideal class group; 1 means unique factorisation.
- **Rank of an elliptic curve**: the number of independent rational points of infinite order.
- **Modular elliptic curve**: one whose L-function comes from a modular form.

## Check yourself

1. Explain in one sentence why the Euler product encodes unique factorisation.
Answer: Multiplying out the geometric series for each prime produces each `1/n^s` exactly once because each `n` has exactly one prime factorisation.

2. What property of the zeros did Hadamard and de la Vallée Poussin need for the prime number theorem?
Answer: That `ζ(s)` has no zeros on the line `Re(s) = 1`.

3. Where must the non-trivial zeros lie if RH is true, and where are they known to lie?
Answer: On the line `Re(s) = 1/2`; unconditionally they lie in the strip `0 < Re(s) < 1`.

4. Is 3 prime in `Z[√-5]`?
Answer: It is irreducible but not prime: it divides `6 = (1 + √-5)(1 - √-5)` but neither factor, since `(1 ± √-5)/3` is not in the ring.

5. What does Mordell's theorem say, and what does Mazur's theorem add?
Answer: The rational points of an elliptic curve over `Q` form a finitely generated abelian group; Mazur lists the 15 possible torsion subgroups.

6. What role does the Frey curve play in the proof of Fermat's Last Theorem?
Answer: A solution would give a semistable elliptic curve that Ribet showed cannot be modular, while Wiles showed every such curve is modular, a contradiction.

7. Name a large open database used to find conjectures in this area.
Answer: The LMFDB, the L-functions and Modular Forms Database.

## Sources and further reading
- [ProofWiki](https://proofwiki.org): proofs of the Euler product formula, the divergence of the sum of prime reciprocals, and results on Gaussian integers.
- [English Wikipedia](https://en.wikipedia.org): "Prime number theorem", "Riemann hypothesis", "Ideal class group", "Mordell–Weil theorem", "Birch and Swinnerton-Dyer conjecture", "Wiles's proof of Fermat's Last Theorem" and "abc conjecture".
- [arXiv preprints](https://arxiv.org): "The Riemann hypothesis is true up to 3·10^12" by Platt and Trudgian (arXiv:2004.09765), and the math.NT listings for current work; check each paper's licence before reuse.
- [Wikibooks](https://en.wikibooks.org): number theory books for exercises on quadratic fields and the zeta function (check each chapter's quality).
- [nLab](https://ncatlab.org): pages on number fields, L-functions and the Langlands program (link only).
