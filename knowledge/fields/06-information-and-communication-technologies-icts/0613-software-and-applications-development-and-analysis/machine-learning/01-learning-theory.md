---
title: Learning theory
subject: 0613/machine-learning
order: 1
levels: [7, 8]
sources: [d2l, wikipedia-en, proofwiki]
further_reading: [arxiv]
---
# Learning theory

Learning theory asks when, and why, a model fitted to a finite sample does well on data it has not seen. Assuming the artificial-intelligence lessons on machine learning and neural networks, this graduate lesson formalises generalisation, develops PAC learning and the VC dimension, revisits bias and variance in the light of double descent, treats regularisation as capacity control, and ends with the open question of why overparameterised deep networks generalise, and how research in the area is done.

## Generalisation as a statistical question

Fix an input space X, a label space Y and an unknown distribution D over X × Y. A **hypothesis** h: X → Y is judged by its **true risk** R(h) = E[ℓ(h(x), y)] for a loss ℓ, here the 0-1 loss unless stated. We only see a sample S of m examples drawn independently from D, and can compute the **empirical risk** R̂_S(h), the average loss on S. **Empirical risk minimisation (ERM)** picks h in a **hypothesis class** H that minimises R̂_S.

The quantity of interest is the **generalisation gap** R(h) − R̂_S(h). For a single fixed h, the law of large numbers drives it to zero; Hoeffding's inequality gives the rate, P(|R̂_S(h) − R(h)| > ε) ≤ 2 exp(−2mε²). The difficulty is that ERM chooses h *after* seeing S, so the chosen hypothesis is biased towards ones that happen to fit S well. Learning theory therefore needs **uniform** bounds that hold for every h in H at once, and their size depends on how rich H is.

The **no-free-lunch theorems** (Wolpert, 1996) show that, averaged over all possible targets, no learner beats any other off the training set: success always rests on assumptions, encoded in H, priors or regularisers. And every bound below assumes test data come from the same D.

## PAC learning

Leslie Valiant's "A theory of the learnable" (Communications of the ACM, 1984) introduced **probably approximately correct (PAC)** learning. A class H is PAC learnable if there is an algorithm and a function m_H(ε, δ) such that for every distribution D (and, in the **realisable** case, a target in H), given m ≥ m_H(ε, δ) examples, the algorithm outputs h with R(h) ≤ ε with probability at least 1 − δ. Valiant also required polynomial running time; later work often treats the sample question separately.

**Finite classes, realisable case.** Call h bad if R(h) > ε. A bad h agrees with all m examples with probability below (1 − ε)^m ≤ e^(−εm). A union bound over at most |H| bad hypotheses gives failure probability at most |H| e^(−εm), which is at most δ once

`m ≥ (ln|H| + ln(1/δ)) / ε`.

**Finite classes, agnostic case.** Drop the assumption that some h is perfect. Hoeffding plus a union bound show that with

`m ≥ (ln|H| + ln(2/δ)) / (2ε²)`

every h has |R̂_S(h) − R(h)| ≤ ε, so ERM's risk is within 2ε of the best in H. Note 1/ε² instead of 1/ε: without a perfect hypothesis, learning costs far more data. Both grow only with ln|H|, roughly the bits needed to name a hypothesis: the root of **Occam's razor** bounds.

## VC dimension

For infinite classes ln|H| is useless. Vapnik and Chervonenkis ("On the uniform convergence of relative frequencies of events to their probabilities", 1971 in English) counted **behaviours** on samples instead.

H **shatters** a set of points if it can realise all 2^k labellings of them. The **VC dimension** d is the size of the largest set H can shatter. The **Sauer–Shelah lemma** (1972) bounds the number Π_H(m) of labellings H can produce on m points: if d is finite, Π_H(m) ≤ Σ_{i=0..d} C(m, i) ≤ (em/d)^d for m ≥ d, polynomial rather than 2^m growth. Using Π_H(2m) in place of |H|, via symmetrisation, gives uniform convergence.

| Class | VC dimension |
|---|---|
| Thresholds on the real line | 1 |
| Intervals on the real line | 2 |
| Half-planes in the plane | 3 |
| Linear classifiers with bias in d dimensions | d + 1 |
| Axis-aligned rectangles in the plane | 4 |
| sign(sin(ωx)), one parameter ω | infinite |

The last row shows that VC dimension is not parameter count.

The **fundamental theorem of statistical learning**, assembled from Vapnik and Chervonenkis and from Blumer, Ehrenfeucht, Haussler and Warmuth ("Learnability and the Vapnik-Chervonenkis dimension", Journal of the ACM, 1989), says that for binary classification with 0-1 loss these are equivalent: finite VC dimension; uniform convergence; ERM PAC-learns H; H is PAC learnable. The agnostic sample complexity is Θ((d + ln(1/δ)) / ε²), the realisable one (d + ln(1/δ)) / ε up to a logarithmic factor; matching lower bounds make VC dimension the right measure for worst-case distributions.

Two refinements matter. **Rademacher complexity** measures how well H can correlate with random ±1 signs on the actual sample; Bartlett and Mendelson (2002) gave bounds of the form R(h) ≤ R̂_S(h) + 2·Rad_m + √(ln(1/δ) / (2m)) for losses in [0, 1], which depend on the data and handle margins and norms. **PAC-Bayes** bounds (McAllester, late 1990s) bound the risk of a *distribution* Q over hypotheses by its empirical risk plus a term that grows with KL(Q‖P), for a prior P fixed before seeing data, and shrinks with m; they give the tightest certificates for neural networks so far.

## Bias, variance and double descent

For squared loss, fix an input x and average over training sets. With y = f(x) + noise of variance σ², the expected error of a learnt predictor ĥ splits exactly:

`E[(ĥ(x) − y)²] = (E[ĥ(x)] − f(x))² + Var[ĥ(x)] + σ²`

that is, bias squared plus variance plus irreducible noise. Geman, Bienenstock and Doursat ("Neural networks and the bias/variance dilemma", Neural Computation, 1992) made this the standard lens: richer models lower bias and raise variance, so test error traces a **U-shaped curve** in capacity.

The U-curve is not the whole story. Belkin, Hsu, Ma and Mandal ("Reconciling modern machine-learning practice and the classical bias–variance trade-off", PNAS, 2019) showed for random-feature models, decision-tree ensembles and small networks that test error rises to a peak at the **interpolation threshold**, where the model has just enough capacity to fit the training set exactly, and then *falls again* as capacity grows further. They named this **double descent**. Nakkiran and colleagues ("Deep Double Descent: Where Bigger Models and More Data Hurt", 2019) found it in deep networks as a function of width and of training epochs, and regimes where more data hurts.

The mechanism is clearest for **minimum-norm interpolation** in linear models. Near the threshold the design matrix is ill-conditioned and the interpolating solution has an enormous norm that amplifies noise. Far beyond it, the minimum-norm interpolator is smooth and spreads noise over many directions that matter little. Bartlett, Long, Lugosi and Tsigler ("Benign Overfitting in Linear Regression", 2019) characterised when interpolating noisy data is still near-optimal: the covariance needs many small eigenvalues to absorb the noise. So double descent does not refute bias-variance: the relevant capacity is something like the norm of the solution found, not the parameter count.

## Regularisation as capacity control

**Structural risk minimisation** (Vapnik) makes the trade-off explicit: nest classes H₁ ⊂ H₂ ⊂ …, and choose the class minimising empirical risk plus a complexity penalty. Explicit regularisers implement this inside one class:

- **Ridge (Tikhonov, L2)**: minimise ‖Xw − y‖² + λ‖w‖², solved by w = (XᵀX + λI)⁻¹Xᵀy. It shrinks most strongly the directions with small eigenvalues of XᵀX, exactly where noise is amplified near the interpolation threshold.
- **Lasso (L1)**, introduced by Tibshirani (1996): the penalty λ‖w‖₁ produces exactly sparse solutions.
- **Norm-based bounds**: for linear predictors with ‖w‖ ≤ B and inputs ‖x‖ ≤ R, the Rademacher complexity is at most BR/√m, independent of dimension.

**Implicit regularisation** is regularisation done by the algorithm rather than the objective. Gradient descent on underdetermined least squares started at zero converges to the minimum-norm solution. On linearly separable data with logistic loss, Soudry and colleagues ("The Implicit Bias of Gradient Descent on Separable Data", 2017) proved that the direction of the weights converges to the maximum-margin separator, even though the loss has no minimum. Early stopping behaves much like an L2 penalty.

## Why do deep networks generalise?

Modern networks often have far more parameters than training examples, yet generalise. Zhang, Bengio, Hardt, Recht and Vinyals ("Understanding deep learning requires rethinking generalization", 2016) sharpened the puzzle: standard image networks reach zero training error on CIFAR-10 even with *random* labels. A class-only explanation such as VC dimension cannot separate real from random labels; the data and the algorithm must matter.

Current lines of attack, each with critics:

- **Norm- and margin-based bounds** correlate with generalisation in some studies but are vacuous for real networks; Nagarajan and Kolter ("Uniform convergence may be unable to explain generalization in deep learning", 2019) built settings where any two-sided uniform-convergence bound must be vacuous.
- **Flatness**: Hochreiter and Schmidhuber ("Flat Minima", 1997) argued that wide, flat basins generalise better; Keskar and colleagues (2016) linked large batches to sharp minima and worse test error. But reparameterising a ReLU network can make a minimum sharp without changing its function (Dinh and colleagues, 2017).
- **PAC-Bayes certificates**: Dziugaite and Roy ("Computing Nonvacuous Generalization Bounds for Deep (Stochastic) Neural Networks with Many More Parameters than Training Data", 2017) optimised a PAC-Bayes bound directly and obtained non-vacuous bounds on MNIST, though for a stochastic network.
- **Infinite-width limits**: in the neural tangent kernel regime (Jacot, Gabriel and Hongler, 2018) training a very wide network is equivalent to kernel regression, which can be analysed exactly. Real networks learn features and leave this regime.

No account yet predicts a realistic network's test error well enough to replace a held-out set.

## Doing research in learning theory

Doctoral work mixes three methods. **Proof**: concentration inequalities (Hoeffding, McDiarmid, Bernstein), symmetrisation, covering numbers, lower bounds such as Fano's method, and random matrix theory for high-dimensional limits. **Controlled experiments** on small settings (random features, two-layer networks, teacher-student models, MNIST, CIFAR-10) where many seeds are affordable. **Large empirical studies** testing whether a complexity measure predicts generalisation across hundreds of trained models, ideally by intervention rather than correlation.

Good questions come from gaps between theory and practice: an effect no bound explains, or an assumption practice violates. Read COLT, NeurIPS, ICML and ICLR proceedings, pick a result whose assumptions you can relax or whose prediction you can test, and start from the smallest model that shows the effect.

## Worked examples

**Example 1: a PAC sample size.** H is the class of conjunctions of literals over n = 10 Boolean variables, such as x₁ ∧ ¬x₄ ∧ x₇. Each variable appears positively, negatively or not at all, giving 3^10 = 59,049 conjunctions, plus the always-false hypothesis: |H| = 59,050, so ln|H| ≈ 10.986. Take ε = 0.05 and δ = 0.01, so ln(1/δ) ≈ 4.605.
- Realisable: m ≥ (10.986 + 4.605) / 0.05 ≈ 311.8, so 312 examples suffice.
- Agnostic: ln(2/δ) ≈ 5.298, and m ≥ (10.986 + 5.298) / (2 × 0.05²) ≈ 3,256.9, so 3,257 examples.
Halving ε doubles the first number (to about 624) but quadruples the second (to about 13,028). Both are worst-case sufficient sizes.

**Example 2: VC dimension of half-planes.** Claim: half-planes in the plane have VC dimension 3.
- Lower bound: take three points not on a line. Any labelling puts at most one point alone on one side, or all on one side; a single point of a triangle can always be cut off from the other two by a line, and "all positive" or "all negative" is trivial. So all 8 labellings are realisable, and the set is shattered.
- Upper bound: take any four points. Either one lies inside the triangle of the other three (label it negative, the outer three positive: a half-plane containing three points contains their triangle, a contradiction), or the four are in convex position (label one diagonal's endpoints positive and the other's negative: each side of a line is convex, so it would contain its whole diagonal, but the two diagonals cross), and if three are collinear, label the middle one opposite to its neighbours. So no four points are shattered.
By Sauer–Shelah with d = 3, on 10 points half-planes produce at most 1 + 10 + 45 + 120 = 176 labellings, against 2^10 = 1,024 for an unrestricted class.

**Example 3: measuring bias and variance.** Fit least-squares polynomials (`np.polyfit`) to y = sin(2πx) + noise with σ = 0.3 at 20 evenly spaced inputs in [0, 1], redraw the noise 2,000 times, and average over a grid of 101 test inputs: bias² is the squared gap between the mean prediction and sin(2πx), variance is the spread of predictions around their mean. Results (NumPy, seed 0):

| Degree | Bias² | Variance | Expected test MSE (adds σ² = 0.09) |
|---|---|---|---|
| 1 | 0.207 | 0.009 | 0.306 |
| 3 | 0.005 | 0.016 | 0.111 |
| 9 | 0.000 | 0.043 | 0.133 |
| 15 | 0.000 | 0.899 | 0.989 |

This is the classical U: bias falls, variance rises, and degree 3 is best.

**Example 4: double descent in a random-feature model.** Inputs are 10-dimensional Gaussians, the target is linear plus noise (σ = 0.5), and there are n = 40 training points. We map inputs through p random ReLU features and fit the output weights by minimum-norm least squares.

```python
import numpy as np

rng = np.random.default_rng(1)
d, n, n_test, sigma = 10, 40, 1000, 0.5
w_true = rng.normal(size=d) / np.sqrt(d)

def data(m):
    X = rng.normal(size=(m, d))
    return X, X @ w_true + sigma * rng.normal(size=m)

def test_error(p, repeats=50):
    errs = []
    for _ in range(repeats):
        X, y = data(n)
        Xt, yt = data(n_test)
        W = rng.normal(size=(d, p)) / np.sqrt(d)      # fixed random first layer
        F, Ft = np.maximum(X @ W, 0), np.maximum(Xt @ W, 0)   # ReLU features
        a = np.linalg.pinv(F) @ y                    # minimum-norm least squares
        errs.append(np.mean((Ft @ a - yt) ** 2))
    return np.median(errs)

for p in [5, 10, 20, 30, 36, 40, 44, 50, 80, 160, 640]:
    print(f"p = {p:4d} features: median test MSE = {test_error(p):7.2f}")
```

Median test errors: 0.62, 0.58, 0.65, 1.33, 3.98, **29.04** at p = 40 = n, then 3.55, 2.14, 0.97, 0.71 and 0.67 at p = 640: a spike exactly at the interpolation threshold, then a second descent. Replacing `pinv` with ridge regression (λ = 1, `np.linalg.solve(F.T @ F + np.eye(p), F.T @ y)`) removes the spike: all medians then lie between 0.47 and 0.63. The noise floor here is σ² = 0.25.

## Common mistakes

- Treating parameter count as capacity. The sine class has one parameter and infinite VC dimension; minimum-norm interpolators with millions of parameters can generalise.
- Reading a uniform bound as a prediction. Worst-case bounds are usually far looser than observed test error.
- Concluding from double descent that "bigger is always better": near the threshold it is much worse, and the second descent need not beat the best small model.

## Key terms

- **True risk / empirical risk**: expected loss under the data distribution / average loss on the sample.
- **PAC learnable**: learnable to error ε with probability 1 − δ from a number of samples depending only on ε and δ.
- **Shattering**: realising every labelling of a set of points.
- **VC dimension**: the size of the largest set a class can shatter.
- **Rademacher complexity**: how well a class can fit random signs on the sample.
- **Bias-variance decomposition**: expected squared error equals bias squared plus variance plus noise.
- **Interpolation threshold**: the capacity at which a model can first fit the training data exactly.
- **Double descent**: test error falling, rising to a peak at the interpolation threshold, then falling again.

## Check yourself

1. Why can Hoeffding's inequality for a single hypothesis not bound the risk of the ERM hypothesis directly?
Answer: ERM picks the hypothesis after seeing the sample, so it is not fixed in advance; a uniform bound over the whole class (a union bound or a capacity argument) is needed.

2. In the finite-class bounds, why does the agnostic case need about 1/ε² samples rather than 1/ε?
Answer: In the realisable case a bad hypothesis survives all m examples with probability about e^(−εm); in the agnostic case every risk must be estimated to within ε, and Hoeffding's bound decays only like e^(−2mε²).

3. What is the VC dimension of intervals on the real line, and why not 3?
Answer: 2. For three points a < b < c, the labelling positive, negative, positive cannot be produced by one interval.

4. State the bias-variance decomposition for squared loss.
Answer: Expected squared error at x equals (E[ĥ(x)] − f(x))² plus Var[ĥ(x)] plus the noise variance σ².

5. Why does the test error peak at the interpolation threshold in minimum-norm regression?
Answer: The feature matrix is close to singular there, so the unique interpolating solution has a huge norm and amplifies the label noise; with more features the minimum-norm interpolator is smoother.

6. What does the random-label experiment of Zhang and colleagues show about VC-style explanations of deep learning?
Answer: The networks can fit random labels perfectly, so the capacity of their class alone cannot explain why they generalise on real labels.

## Sources and further reading

- [arXiv preprints](https://arxiv.org): "Reconciling modern machine learning practice and the bias-variance trade-off" (Belkin, Hsu, Ma and Mandal, 2018); "Deep Double Descent: Where Bigger Models and More Data Hurt" (Nakkiran and others, 2019); "Benign Overfitting in Linear Regression" (Bartlett, Long, Lugosi and Tsigler, 2019); "Understanding deep learning requires rethinking generalization" (Zhang and others, 2016); "Computing Nonvacuous Generalization Bounds for Deep (Stochastic) Neural Networks with Many More Parameters than Training Data" (Dziugaite and Roy, 2017).
- [Dive into Deep Learning](https://d2l.ai): the chapters on generalisation and weight decay, with code.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Probably approximately correct learning", "Vapnik–Chervonenkis dimension", "Rademacher complexity", "Bias–variance tradeoff" and "Double descent".
- [ProofWiki](https://proofwiki.org): proofs of Markov's and Chebyshev's inequalities, a first step towards concentration of measure.
