---
title: Probability
subject: 0542/statistics
order: 1
levels: [3, 6]
sources: [openintro-statistics, wikipedia-en, proofwiki]
further_reading: [mit-ocw]
---
# Probability

Probability is the mathematics of uncertainty. It tells us how likely events are, how to update our beliefs when new evidence arrives, and what to expect on average when chance is involved. It underlies statistics, insurance, weather forecasts, medical testing, quality control, games, physics and machine learning, where models output probabilities rather than certainties. This lesson covers the basic rules, conditional probability and Bayes' theorem, random variables, expected value and variance, and the two most important distributions: the binomial and the normal.

## Outcomes, events and the meaning of probability

A **random experiment** is a process whose result is uncertain, like rolling a die. Its possible results are **outcomes**, and the set of all outcomes is the **sample space** `S`. For one die, `S = {1, 2, 3, 4, 5, 6}`. An **event** is a set of outcomes, such as "roll an even number" `= {2, 4, 6}`.

A probability is a number between 0 and 1 attached to each event. 0 means impossible, 1 means certain. There are several ways to interpret it:

- **Classical:** when all outcomes are equally likely, `P(A) = (number of outcomes in A) / (number of outcomes in S)`. So `P(even) = 3/6 = 1/2`.
- **Frequentist:** probability is the long-run proportion of times the event happens if the experiment is repeated many times. The **law of large numbers** says that observed proportions settle towards the true probability as the number of trials grows.
- **Subjective (Bayesian):** probability measures a degree of belief, which is updated as evidence comes in. "There is a 70% chance our product launches on time" is this kind of probability.

All three obey the same mathematical rules, set out as axioms by the Russian mathematician Andrey Kolmogorov in 1933: probabilities are never negative, `P(S) = 1`, and the probabilities of events that cannot happen together add up.

## The basic rules

Let `A` and `B` be events.

- **Complement rule:** `P(not A) = 1 - P(A)`. This is often the easiest route: the chance of at least one six in four rolls of a die is `1 - (5/6)^4 ≈ 0.518`.
- **Addition rule:** `P(A or B) = P(A) + P(B) - P(A and B)`. We subtract the overlap because it was counted twice. If `A` and `B` are **mutually exclusive** (cannot both happen), the overlap is 0 and `P(A or B) = P(A) + P(B)`.
- **Multiplication rule:** `P(A and B) = P(A) × P(B | A)`, where `P(B | A)` is the probability of `B` given that `A` happened (see the next section).
- **Independence:** `A` and `B` are independent if knowing one happened does not change the probability of the other, `P(B | A) = P(B)`. Then `P(A and B) = P(A) × P(B)`. Separate coin tosses are independent.

Example with two dice (36 equally likely ordered outcomes): the sum is 7 for `(1,6), (2,5), (3,4), (4,3), (5,2), (6,1)`, so `P(sum = 7) = 6/36 = 1/6`.

Do not confuse "mutually exclusive" with "independent". If two events with positive probability are mutually exclusive, they are strongly dependent: knowing one happened tells you the other certainly did not.

## Conditional probability

The probability of `A` given `B` is

`P(A | B) = P(A and B) / P(B)` (provided `P(B) > 0`)

Think of it as shrinking the sample space to the cases where `B` happened and asking what fraction of those also have `A`.

A two-way table makes this concrete. Suppose 200 students are surveyed:

| | Plays sport | Does not | Total |
|---|---|---|---|
| Upper year | 45 | 55 | 100 |
| Lower year | 65 | 35 | 100 |
| Total | 110 | 90 | 200 |

`P(plays sport) = 110/200 = 0.55`. But `P(plays sport | upper year) = 45/100 = 0.45`, while `P(plays sport | lower year) = 65/100 = 0.65`. Because these differ, year and sport are not independent.

Drawing without replacement is a common source of dependence. The chance that two cards drawn from a 52-card deck are both aces is `(4/52) × (3/51) ≈ 0.0045`, because after the first ace only 3 aces remain among 51 cards.

**Law of total probability.** If events `B_1, ..., B_k` split the sample space into non-overlapping pieces, then

`P(A) = P(A | B_1) P(B_1) + ... + P(A | B_k) P(B_k)`

For instance, if factory X makes 60% of a company's parts with a 2% defect rate and factory Y makes 40% with a 5% defect rate, the overall defect rate is `0.6 × 0.02 + 0.4 × 0.05 = 0.032`, or 3.2%.

## Bayes' theorem

Often we know `P(evidence | cause)` but want `P(cause | evidence)`. **Bayes' theorem**, named after the eighteenth-century English minister and mathematician Thomas Bayes, reverses the conditioning:

`P(A | B) = P(B | A) P(A) / P(B)`

where `P(B)` is usually found by the law of total probability. In words: the updated (posterior) probability of `A` equals the prior probability times how well `A` explains the evidence, scaled so the probabilities add to 1.

The most famous application is medical testing, and the result surprises most people. Suppose a disease affects 1% of a population. A test detects it 95% of the time when it is present (**sensitivity**), and wrongly signals it in 5% of healthy people (a **false positive** rate of 5%). You test positive. How likely is it that you have the disease?

Imagine 10,000 people:

| | Test positive | Test negative | Total |
|---|---|---|---|
| Have disease | 95 | 5 | 100 |
| Healthy | 495 | 9,405 | 9,900 |
| Total | 590 | 9,410 | 10,000 |

Of the 590 positives, only 95 are truly ill: `95/590 ≈ 0.161`. So a positive result raises the probability from 1% to about 16%, not to 95%. The reason is that the healthy group is so large that even a small false positive rate produces many more false alarms than true cases. Ignoring how rare a condition is to begin with is called **base rate neglect**.

Bayes' theorem also explains why repeat testing helps. If the same person takes a second, independent test and it is also positive, the 16% becomes the new prior, and the posterior rises to about 78%.

Bayesian reasoning is central in AI: spam filters, recommendation systems and many machine learning methods update probabilities as data arrives, and a classifier's output can be read as a probability of each class given the input.

## Random variables, expected value and variance

A **random variable** assigns a number to each outcome. `X` = "the number shown on a die" or "the number of heads in 10 tosses". A **discrete** random variable takes separate values (counts); a **continuous** one can take any value in a range (height, time).

A discrete random variable has a **probability distribution** listing each value and its probability; the probabilities add to 1.

The **expected value** (mean) is the probability-weighted average:

`E(X) = Σ x · P(X = x)`

For a fair die, `E(X) = (1 + 2 + 3 + 4 + 5 + 6)/6 = 3.5`. You can never roll 3.5; the expected value is the long-run average over many rolls, not a likely single result.

Expected value guides decisions under uncertainty. A game costs 2 to play and pays 10 if you roll a six. Your expected net gain is `10 × (1/6) - 2 ≈ -0.33` per game, so on average you lose about a third of a unit each time. Casinos and insurance companies rely on this: individual results vary, but averages over many plays are very predictable.

The **variance** measures spread around the mean:

`Var(X) = E[(X - μ)^2] = E(X^2) - μ^2`

and the **standard deviation** is `σ = sqrt(Var(X))`. For the die, `E(X^2) = (1 + 4 + 9 + 16 + 25 + 36)/6 = 91/6`, so `Var(X) = 91/6 - 12.25 = 35/12 ≈ 2.92` and `σ ≈ 1.71`.

Useful rules: `E(aX + b) = a E(X) + b`, `Var(aX + b) = a^2 Var(X)`, and `E(X + Y) = E(X) + E(Y)` always. For independent `X` and `Y`, also `Var(X + Y) = Var(X) + Var(Y)`.

## The binomial distribution

Many situations count successes in a fixed number of independent tries, each with the same chance of success: heads in coin tosses, defective items in a batch, free throws made. If there are `n` trials, each succeeding with probability `p`, the number of successes `X` follows a **binomial distribution**, `X ~ Bin(n, p)`, with

`P(X = k) = C(n, k) p^k (1 - p)^(n - k)`

where `C(n, k) = n! / (k!(n - k)!)` counts the ways to choose which `k` trials succeed. Its mean and variance are

`E(X) = np` and `Var(X) = np(1 - p)`

For 10 fair coin tosses, `P(exactly 6 heads) = C(10, 6) / 2^10 = 210/1024 ≈ 0.205`. The mean is 5 heads and the standard deviation is `sqrt(10 × 0.25) ≈ 1.58`.

The four conditions to check before using the binomial model: a fixed number of trials, two outcomes per trial, independent trials, and the same probability of success each time. Drawing without replacement from a small group breaks independence.

## Continuous distributions and the normal distribution

For a continuous random variable, the probability of any exact value is 0 (the chance someone is exactly 170.000... cm tall). Instead, probability is spread out according to a **probability density function** `f(x)`, and probabilities are areas under its curve: `P(a ≤ X ≤ b)` is the integral of `f` from `a` to `b`. The total area is 1.

The most important continuous distribution is the **normal distribution**, the symmetric bell-shaped curve, written `N(μ, σ)` with mean `μ` and standard deviation `σ`. Many measurements, such as measurement errors and many biological traits, are approximately normal. Its importance comes largely from the **central limit theorem**: the sum or average of many independent random quantities tends to be approximately normal, whatever their own distribution. (The next lesson uses this heavily.)

The **68-95-99.7 rule**: for a normal distribution, about 68% of values lie within 1 standard deviation of the mean, about 95% within 2, and about 99.7% within 3.

To compute other normal probabilities, convert to a **z-score**:

`z = (x - μ) / σ`

which says how many standard deviations `x` is from the mean. Then `Z` follows the **standard normal** `N(0, 1)`, whose probabilities come from tables or software. Two values worth remembering: 95% of the standard normal lies between -1.96 and 1.96, and 5% lies above 1.645.

The binomial and normal are linked: when `n` is large enough that `np` and `n(1 - p)` are both at least about 10, `Bin(n, p)` is close to a normal with mean `np` and standard deviation `sqrt(np(1 - p))`.

## Worked examples

**Example 1: Bayes with a defective part.** Using the factories above (X makes 60% of parts with 2% defective; Y makes 40% with 5% defective), a randomly chosen part is defective. What is the probability it came from factory Y?

1. `P(defective) = 0.6 × 0.02 + 0.4 × 0.05 = 0.012 + 0.020 = 0.032`.
2. `P(Y | defective) = P(defective | Y) P(Y) / P(defective) = 0.020 / 0.032 = 0.625`.
3. Although Y makes fewer parts, it accounts for 62.5% of the defects.

**Example 2: binomial free throws.** A basketball player makes 80% of free throws, independently. In 5 attempts, what is the probability of making exactly 4? At least 4?

1. `X ~ Bin(5, 0.8)`.
2. `P(X = 4) = C(5, 4) × 0.8^4 × 0.2 = 5 × 0.4096 × 0.2 = 0.4096`.
3. `P(X = 5) = 0.8^5 = 0.32768`.
4. `P(X ≥ 4) = 0.4096 + 0.32768 ≈ 0.737`.

**Example 3: normal heights.** Adult heights in a population are roughly `N(170, 10)` in centimetres. What proportion is taller than 185 cm? Between 150 and 180 cm?

1. For 185: `z = (185 - 170)/10 = 1.5`. From the standard normal, `P(Z > 1.5) ≈ 0.0668`, so about 6.7%.
2. For 150 and 180: `z = -2` and `z = 1`. `P(-2 < Z < 1) = P(Z < 1) - P(Z < -2) ≈ 0.8413 - 0.0228 ≈ 0.819`, so about 82%.

**Example 4: the birthday problem.** In a group of 23 people (ignoring leap days and assuming birthdays are equally likely and independent), what is the chance that at least two share a birthday?

1. Use the complement: the chance all 23 birthdays differ is `(365/365) × (364/365) × ... × (343/365)`.
2. This product is about 0.4927.
3. So `P(at least one shared birthday) ≈ 1 - 0.4927 = 0.507`, just over a half, far higher than most people guess, because there are `C(23, 2) = 253` pairs of people.

## Common mistakes

- Confusing `P(A | B)` with `P(B | A)`. The chance a positive test means disease is not the chance disease gives a positive test.
- Ignoring base rates when interpreting evidence.
- Adding probabilities of events that can happen together without subtracting the overlap.
- Multiplying probabilities of events that are not independent as if they were.
- The **gambler's fallacy**: believing that after five heads, tails is "due". Independent tosses have no memory.
- Treating "mutually exclusive" and "independent" as the same thing.
- Reading the expected value as the most likely single result.
- Using the binomial model when trials are not independent or the success probability changes.
- Forgetting that for a continuous variable, `P(X = a) = 0`, so `P(X ≤ a)` and `P(X < a)` are equal.

## Key terms

- **Sample space**: the set of all possible outcomes of an experiment.
- **Event**: a set of outcomes.
- **Conditional probability**: `P(A | B) = P(A and B)/P(B)`.
- **Independent events**: events where one occurring does not change the probability of the other.
- **Bayes' theorem**: `P(A | B) = P(B | A) P(A) / P(B)`.
- **Base rate**: how common something is before any evidence is considered (the prior probability).
- **Random variable**: a numerical value determined by a random outcome.
- **Expected value**: the long-run average value, `Σ x P(X = x)`.
- **Variance and standard deviation**: measures of spread; standard deviation is the square root of variance.
- **Binomial distribution**: the number of successes in `n` independent trials with success probability `p`.
- **Normal distribution**: the symmetric bell curve described by its mean and standard deviation.
- **z-score**: `(x - μ)/σ`, the number of standard deviations from the mean.

## Check yourself

1. A bag has 3 red and 5 blue balls. Two are drawn without replacement. What is the probability both are red?
Answer: `(3/8) × (2/7) = 6/56 = 3/28 ≈ 0.107`.

2. `P(A) = 0.5`, `P(B) = 0.4` and `P(A and B) = 0.2`. Find `P(A or B)`. Are `A` and `B` independent?
Answer: `0.5 + 0.4 - 0.2 = 0.7`. Yes, since `0.5 × 0.4 = 0.2`.

3. With 10 fair coin tosses, what is the probability of at least 8 heads?
Answer: `(C(10,8) + C(10,9) + C(10,10))/1024 = (45 + 10 + 1)/1024 = 56/1024 ≈ 0.0547`.

4. A lottery ticket costs 5 and has a 1 in 1,000 chance of paying 2,000. What is the expected net gain?
Answer: `2000 × 0.001 - 5 = 2 - 5 = -3` per ticket.

5. For `X ~ Bin(100, 0.3)`, give the mean and standard deviation.
Answer: Mean `100 × 0.3 = 30`; standard deviation `sqrt(100 × 0.3 × 0.7) = sqrt(21) ≈ 4.58`.

6. Test scores are `N(60, 8)`. What score has a z-score of 2.5?
Answer: `60 + 2.5 × 8 = 80`.

7. In the medical test example, why is a positive result only about 16% likely to mean disease?
Answer: Because the disease is rare: among 10,000 people, 495 healthy people test positive by mistake, far more than the 95 true cases.

8. If `X` has mean 4 and variance 9, what are the mean and standard deviation of `Y = 2X + 1`?
Answer: Mean `2 × 4 + 1 = 9`; variance `4 × 9 = 36`, so standard deviation 6.

## Sources and further reading
- [OpenIntro Statistics](https://www.openintro.org/book/os/): chapters 3 and 4 on probability, conditional probability, random variables and the normal and binomial distributions.
- [MIT OpenCourseWare](https://ocw.mit.edu): the course 18.05 Introduction to Probability and Statistics, which covers Bayesian updating with many worked problems.
- [English Wikipedia](https://en.wikipedia.org): articles "Bayes' theorem", "Base rate fallacy", "Binomial distribution", "Normal distribution" and "Birthday problem".
- [ProofWiki](https://proofwiki.org): proofs of Bayes' theorem, the law of total probability and the mean and variance of the binomial distribution.
