---
title: Random variables and limit theorems
subject: 0542/probability-theory
order: 1
levels: [6, 7]
sources: [openintro-statistics, wikipedia-en, d2l, proofwiki]
further_reading: [mit-ocw]
---
# Random variables and limit theorems

Single random events, such as one coin toss or one patient's response to a drug, are unpredictable. Yet averages over many events are remarkably predictable: casinos and insurers rely on it, and so does every opinion poll and every machine learning model trained on data. This lesson explains why. We define random variables and their distributions, learn the rules for expectation and variance, handle several random variables at once with joint distributions, covariance and independence, and then prove the law of large numbers and see the central limit theorem at work in a simulation. We finish with Markov chains, the simplest model of randomness that unfolds step by step.

## Random variables and distributions

A **random variable** is a numerical quantity whose value depends on chance: the number shown by a die, the number of heads in ten tosses, tomorrow's rainfall in millimetres. Formally it is a function from the set of possible outcomes to the real numbers, but thinking of it as "a number we have not observed yet" is enough for most purposes. We write random variables with capital letters (`X`) and particular values with small ones (`x`).

A **discrete** random variable takes separate values, which can be listed. Its distribution is given by a **probability mass function** (pmf) `p(x) = P(X = x)`, with all values non-negative and summing to 1. A **continuous** random variable takes values in a continuum, and any single exact value has probability 0. Its distribution is given by a **probability density function** (pdf) `f(x)`, where probabilities are areas under the curve: `P(a ≤ X ≤ b) = ∫ f(x) dx` from `a` to `b`, and the total area is 1.

Both kinds have a **cumulative distribution function** (cdf) `F(x) = P(X ≤ x)`, which rises from 0 to 1.

The distributions you will meet most often:

| Distribution | Models | Mean | Variance |
|---|---|---|---|
| Bernoulli(`p`) | one trial, success 1 or failure 0 | `p` | `p(1 - p)` |
| Binomial(`n, p`) | successes in `n` independent trials | `np` | `np(1 - p)` |
| Poisson(`λ`) | counts of rare events in a fixed time or space | `λ` | `λ` |
| Uniform(`a, b`) | any value in `[a, b]` equally likely | `(a + b)/2` | `(b - a)^2 / 12` |
| Exponential(`λ`) | waiting time until the next random event | `1/λ` | `1/λ^2` |
| Normal(`μ, σ^2`) | sums of many small effects; measurement error | `μ` | `σ^2` |

The binomial pmf is `P(X = k) = C(n, k) p^k (1 - p)^(n - k)`, where `C(n, k)` counts the ways to choose which `k` trials succeed. The Poisson pmf is `P(X = k) = e^(-λ) λ^k / k!`. The normal distribution has the familiar bell curve, with about 68%, 95% and 99.7% of its probability within 1, 2 and 3 standard deviations of the mean.

## Expectation and variance

The **expectation** (or expected value, or mean) of `X` is its probability-weighted average:

`E[X] = Σ x p(x)` for discrete `X`, or `E[X] = ∫ x f(x) dx` for continuous `X`.

It is the long-run average value, not necessarily a value `X` can take: a fair die has `E[X] = (1 + 2 + ... + 6)/6 = 3.5`.

The **variance** measures spread around the mean:

`Var(X) = E[(X - μ)^2] = E[X^2] - (E[X])^2`, where `μ = E[X]`.

The **standard deviation** `σ = sqrt(Var(X))` is in the same units as `X`. For the die, `E[X^2] = (1 + 4 + 9 + 16 + 25 + 36)/6 = 91/6`, so `Var(X) = 91/6 - 12.25 = 35/12 ≈ 2.917` and `σ ≈ 1.708`.

The rules that make these quantities so useful:

- **Linearity of expectation**: `E[aX + bY + c] = a E[X] + b E[Y] + c`, **always**, whether or not `X` and `Y` are independent.
- **Scaling of variance**: `Var(aX + c) = a^2 Var(X)`. Adding a constant shifts but does not spread; multiplying by `a` multiplies spread by `|a|`.
- **Variance of a sum**: `Var(X + Y) = Var(X) + Var(Y) + 2 Cov(X, Y)`. When `X` and `Y` are independent, the covariance is 0 and variances simply add.

Linearity is surprisingly powerful. The expected number of heads in `n` tosses is `n` times the expected number in one toss, `np`, without any need for the binomial formula. And because independent variances add, the variance of the binomial is `n` times the Bernoulli variance, `np(1 - p)`.

## Joint distributions, covariance and independence

Often we care about several random variables together, such as height and weight, or the returns of two shares. Their **joint distribution** gives the probability of every combination. For discrete variables it is a table `p(x, y) = P(X = x and Y = y)`. Adding along rows or columns gives the **marginal distributions** of `X` alone and `Y` alone. Dividing a row by its total gives a **conditional distribution**, such as the distribution of `Y` given `X = 1`.

`X` and `Y` are **independent** if `p(x, y) = p_X(x) p_Y(y)` for every pair: knowing one tells you nothing about the other. Independence gives `E[XY] = E[X] E[Y]`.

**Covariance** measures how two variables move together:

`Cov(X, Y) = E[(X - μ_X)(Y - μ_Y)] = E[XY] - E[X] E[Y]`

Positive covariance means they tend to be high together; negative means one tends to be high when the other is low. Its size depends on units, so we standardise it as the **correlation**

`ρ = Cov(X, Y) / (σ_X σ_Y)`

which always lies between -1 and 1 (a consequence of the Cauchy-Schwarz inequality) and equals ±1 only when `Y` is an exact straight-line function of `X`.

A warning: independence implies zero covariance, but **zero covariance does not imply independence**: if `X` is equally likely to be -1, 0 or 1 and `Y = X^2`, then `Cov(X, Y) = E[X^3] - E[X] E[X^2] = 0 - 0 = 0`, yet `Y` is completely determined by `X`. Correlation only detects straight-line relationships.

## The law of large numbers

Let `X_1, X_2, ..., X_n` be **independent and identically distributed** (i.i.d.), each with mean `μ` and variance `σ^2`, for instance repeated rolls of a die. Their **sample mean** is

`X̄_n = (X_1 + ... + X_n) / n`

By linearity, `E[X̄_n] = μ`. Because the variables are independent, their variances add, so

`Var(X̄_n) = n σ^2 / n^2 = σ^2 / n`

The spread of the average shrinks as `n` grows; its standard deviation, the **standard error**, is `σ / sqrt n`. To halve the standard error, you need four times as much data.

Now use **Chebyshev's inequality**, which holds for any random variable with finite variance:

`P(|Y - E[Y]| ≥ k) ≤ Var(Y) / k^2`

Applied to `X̄_n`, it gives `P(|X̄_n - μ| ≥ ε) ≤ σ^2 / (n ε^2)`, which tends to 0 as `n` grows, for any fixed `ε > 0`. This is the **weak law of large numbers**: the sample mean gets arbitrarily close to the true mean with probability approaching 1. (The **strong law** says more: with probability 1, the sequence of sample means actually converges to `μ`.) A version of the law was proved by Jakob Bernoulli, published in 1713.

In a simulation of 100,000 die rolls, the running average was 4.4 after 10 rolls, 3.61 after 100, 3.512 after 1,000 and 3.507 after 100,000, closing in on 3.5.

The law of large numbers is what justifies estimating probabilities by frequencies, averages by sample averages, and the expected loss of a machine learning model by its average loss on many examples. It does **not** say that outcomes "balance out" in the short run. After five heads in a row, a fair coin is still 50:50; the excess of heads is not cancelled but diluted by later tosses. Believing otherwise is the **gambler's fallacy**.

## The central limit theorem

The law of large numbers says where the average goes. The **central limit theorem** (CLT) describes the shape of its random fluctuations around that point:

If `X_1, ..., X_n` are i.i.d. with mean `μ` and finite variance `σ^2`, then for large `n` the standardised mean `(X̄_n - μ) / (σ / sqrt n)` has approximately the standard normal distribution, whatever the shape of the original distribution.

Equivalently, the sum `X_1 + ... + X_n` is approximately normal with mean `nμ` and variance `nσ^2`. The original distribution can be skewed, lumpy or discrete; averaging washes the shape away and leaves a bell curve. This explains why the normal distribution is so common in nature: many measured quantities are the sum of many small independent effects.

**A simulation.** The following Python code rolls 30 dice, takes the average, and repeats this 100,000 times:

```
import numpy as np
rng = np.random.default_rng(1)
means = rng.integers(1, 7, size=(100000, 30)).mean(axis=1)
print(means.mean(), means.std())
```

Theory predicts a mean of 3.5 and a standard error of `sqrt(35/12) / sqrt(30) ≈ 0.312`. One run gave a mean of about 3.4996 and a standard deviation of about 0.313. A histogram of the 100,000 averages looks like a bell curve, even though a single die is flat (uniform on 1 to 6). And about 95.1% of the averages fell within `1.96 × 0.312` of 3.5, matching the normal distribution's 95%. (Exact figures vary slightly with the random seed.)

**How large is "large"?** For roughly symmetric distributions, `n` of 30 is often plenty; for very skewed ones, many more may be needed. The CLT is the basis of confidence intervals and many hypothesis tests, and of the normal approximation to the binomial: the number of heads in 100 fair tosses is approximately normal with mean 50 and standard deviation `sqrt(100 × 0.25) = 5`.

## Markov chains

So far the random variables have been independent. Many processes have memory, but only a short one: tomorrow's weather depends on today's, a board game position depends on the previous position and the dice. A **Markov chain** is a sequence of random states in which the next state depends only on the current one, not on the earlier history. This is the **Markov property**, named after Andrey Markov, who studied such chains in the early 1900s.

A chain with finitely many states is described by a **transition matrix** `P`, where `P_ij` is the probability of moving from state `i` to state `j`; each row sums to 1. If the row vector `π_t` holds the probabilities of being in each state at time `t`, then

`π_(t+1) = π_t P`, and so `π_t = π_0 P^t`.

A **stationary distribution** `π` satisfies `π P = π`: if the chain starts with these probabilities, it keeps them forever. In linear algebra terms, `π` is a left eigenvector of `P` with eigenvalue 1. For a chain that can get from any state to any other (**irreducible**) and does not cycle in a fixed rhythm (**aperiodic**), the stationary distribution is unique, the chain converges to it from any starting point, and the long-run fraction of time spent in each state equals its stationary probability. This is a law of large numbers for dependent sequences.

Markov chains are everywhere: queueing models, genetics, the random-surfer model of web page ranking, text generation by predicting the next word, and **Markov chain Monte Carlo** (MCMC), which samples from complicated distributions in Bayesian statistics and physics by running a chain whose stationary distribution is the one wanted.

## Worked examples

**Example 1: the sum of two dice.** Let `S = X_1 + X_2` for two fair dice.

1. Linearity: `E[S] = 3.5 + 3.5 = 7`.
2. The dice are independent, so variances add: `Var(S) = 35/12 + 35/12 = 35/6 ≈ 5.833`, and `σ_S ≈ 2.415`.
3. Compare `2X_1` (one die doubled): `E = 7` too, but `Var(2X_1) = 4 × 35/12 = 35/3 ≈ 11.67`, twice as spread. Averaging independent results reduces spread; doubling one result does not.

**Example 2: a joint distribution.** `X` and `Y` each take values 0 or 1, with `P(0, 0) = 0.4`, `P(0, 1) = 0.1`, `P(1, 0) = 0.2`, `P(1, 1) = 0.3`.

1. Marginals: `P(X = 1) = 0.2 + 0.3 = 0.5`, `P(Y = 1) = 0.1 + 0.3 = 0.4`. So `E[X] = 0.5`, `E[Y] = 0.4`.
2. Independence check: `P(1, 1) = 0.3`, but `P(X = 1) P(Y = 1) = 0.2`. Not independent.
3. `E[XY] = P(1, 1) = 0.3`, so `Cov(X, Y) = 0.3 - 0.5 × 0.4 = 0.1`.
4. `Var(X) = 0.5 × 0.5 = 0.25`, `Var(Y) = 0.4 × 0.6 = 0.24`, so `ρ = 0.1 / sqrt(0.25 × 0.24) ≈ 0.408`.
5. `Var(X + Y) = 0.25 + 0.24 + 2 × 0.1 = 0.69`.
6. Conditional: `P(Y = 1 | X = 1) = 0.3 / 0.5 = 0.6`, compared with `P(Y = 1 | X = 0) = 0.1 / 0.5 = 0.2`.

**Example 3: normal approximation.** Estimate the probability of at least 60 heads in 100 fair tosses.

1. Heads `X` is binomial with mean 50 and standard deviation 5.
2. With a continuity correction (treating "at least 60" as "above 59.5"), `z = (59.5 - 50)/5 = 1.9`.
3. `P(Z > 1.9) ≈ 0.0287`. The exact binomial probability is about 0.0284, very close.

**Example 4: a weather Markov chain.** States: sunny (S) and rainy (R). From S: 90% S, 10% R. From R: 50% S, 50% R. So `P = [[0.9, 0.1], [0.5, 0.5]]`.

1. Two steps: `P^2 = [[0.86, 0.14], [0.70, 0.30]]`. If today is sunny, the chance of rain the day after tomorrow is 0.14.
2. Stationary distribution: solve `π_S = 0.9 π_S + 0.5 π_R` with `π_S + π_R = 1`. This gives `0.1 π_S = 0.5 π_R`, so `π_S = 5 π_R`, hence `π = (5/6, 1/6) ≈ (0.833, 0.167)`.
3. Check: `(5/6)(0.9) + (1/6)(0.5) = 0.75 + 0.0833 = 5/6`. In the long run, about one day in six is rainy. (The other eigenvalue of `P` is 0.4, so the influence of the starting state shrinks by a factor of 0.4 each day.)

## Common mistakes

- Treating a density value as a probability. For continuous variables, only areas under the density are probabilities, and a density can exceed 1.
- Adding standard deviations instead of variances for independent variables.
- Using `Var(X + Y) = Var(X) + Var(Y)` when `X` and `Y` are correlated; the covariance term is missing.
- Concluding that zero correlation means independence.
- Believing in the "law of averages" in the gambler's sense: past outcomes do not make future independent outcomes more or less likely.
- Applying the central limit theorem to a single observation, or to a tiny sample from a very skewed distribution.
- Forgetting that the CLT is about averages or sums; it does not make the data themselves normal.

## Key terms

- **Random variable**: a numerical quantity determined by chance.
- **Probability mass function**: `P(X = x)` for a discrete variable.
- **Probability density function**: a function whose areas give probabilities for a continuous variable.
- **Expectation**: the probability-weighted average of a random variable.
- **Variance**: `E[(X - μ)^2]`, the average squared distance from the mean.
- **Joint distribution**: the probabilities of combinations of values of several variables.
- **Independence**: joint probabilities equal products of marginal probabilities.
- **Covariance and correlation**: measures of linear association; correlation lies between -1 and 1.
- **i.i.d.**: independent and identically distributed.
- **Standard error**: `σ / sqrt n`, the standard deviation of a sample mean.
- **Law of large numbers**: sample means converge to the true mean.
- **Central limit theorem**: standardised sums and means of i.i.d. variables become approximately normal.
- **Markov chain**: a random sequence whose next state depends only on the current one.
- **Stationary distribution**: a distribution `π` with `πP = π`, unchanged by the chain.

## Check yourself

1. A random variable takes values 0, 1 and 2 with probabilities 0.5, 0.3 and 0.2. Find its mean and variance.
Answer: `E[X] = 0.3 + 0.4 = 0.7`. `E[X^2] = 0.3 + 0.8 = 1.1`. `Var(X) = 1.1 - 0.49 = 0.61`.

2. If `Var(X) = 4`, what is `Var(3X - 7)`?
Answer: `9 × 4 = 36`. The constant does not affect variance.

3. Calls arrive at a help desk as a Poisson process with an average of 3 per minute. What is the probability of no calls in a given minute?
Answer: `e^(-3) ≈ 0.0498`, about 5%.

4. How many observations are needed to make the standard error of a mean 10 times smaller?
Answer: 100 times as many, since the standard error is `σ / sqrt n`.

5. Use Chebyshev's inequality: at least what fraction of any distribution lies within 2 standard deviations of its mean?
Answer: At least `1 - 1/2^2 = 3/4`. (For a normal distribution the true figure is about 95%; Chebyshev holds for every distribution, so it is cautious.)

6. The average of 50 independent measurements, each with standard deviation 10, is taken. Approximately what is the probability that it is within 2.8 of the true mean?
Answer: The standard error is `10 / sqrt 50 ≈ 1.414`, so 2.8 is about 1.98 standard errors. By the CLT the probability is about 95%.

7. A two-state chain has `P = [[0.7, 0.3], [0.2, 0.8]]`. Find its stationary distribution.
Answer: `0.3 π_1 = 0.2 π_2`, so `π_2 = 1.5 π_1`; with `π_1 + π_2 = 1`, `π = (0.4, 0.6)`.

## Sources and further reading
- [OpenIntro Statistics](https://www.openintro.org/book/os/): free textbook chapters on random variables, the normal and binomial distributions, and sampling distributions.
- [MIT OpenCourseWare](https://ocw.mit.edu): courses 6.041 Probabilistic Systems Analysis and 18.600 Probability and Random Variables, with lectures on limit theorems and Markov chains.
- [English Wikipedia](https://en.wikipedia.org): articles "Random variable", "Law of large numbers", "Central limit theorem", "Covariance" and "Markov chain".
- [Dive into Deep Learning](https://d2l.ai): the sections on probability and on random variables in the mathematics appendix, showing how these ideas are used in machine learning.
- [ProofWiki](https://proofwiki.org): proofs of Chebyshev's inequality and the weak law of large numbers.
