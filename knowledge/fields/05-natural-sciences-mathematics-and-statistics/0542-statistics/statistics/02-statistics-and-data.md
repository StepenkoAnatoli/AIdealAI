---
title: Statistics and data
subject: 0542/statistics
order: 2
levels: [3, 6]
sources: [openintro-statistics, wikipedia-en]
further_reading: [mit-ocw]
---
# Statistics and data

Statistics is the science of learning from data in the presence of variation and uncertainty. Probability, from the previous lesson, starts from a known model and predicts data; statistics works the other way, starting from data and asking what can be said about the world that produced it. This lesson covers how to summarise data, how to collect it without fooling yourself, how to estimate an unknown quantity with a confidence interval, how hypothesis tests work and what p-values mean, why correlation does not prove causation, and how to fit a straight line with regression. These ideas are essential for reading news and research critically.

## Types of data and describing them

A dataset records **variables** for a set of **cases**. Variables come in two main kinds:

- **Categorical** variables put cases into groups: blood type, country, yes/no answers.
- **Numerical** (quantitative) variables are measured or counted numbers: height, income, number of siblings.

For categorical data, we report counts and proportions and draw bar charts. For numerical data, we describe three things: the **centre**, the **spread** and the **shape** of the distribution.

**Measures of centre**

- **Mean**: add all values and divide by how many there are, `x̄ = Σx / n`.
- **Median**: the middle value when the data are sorted (the average of the two middle values if `n` is even).
- **Mode**: the most frequent value.

The mean uses every value but is pulled by extreme ones; the median is **robust**, meaning it hardly moves when one value is extreme. That is why incomes and house prices, which have long right tails, are usually reported by median.

**Measures of spread**

- **Range**: maximum minus minimum. Simple but sensitive to extremes.
- **Interquartile range (IQR)**: `Q3 - Q1`, the spread of the middle half of the data. `Q1` (first quartile) has a quarter of the data below it, `Q3` three quarters. Software packages use slightly different rules for quartiles, so small differences between tools are normal.
- **Standard deviation**: roughly the typical distance of values from the mean. For a sample,

  `s = sqrt( Σ(x - x̄)^2 / (n - 1) )`

  The square of `s` is the sample **variance**. Dividing by `n - 1` rather than `n` corrects for measuring deviations from the sample mean instead of the unknown true mean.

**Shape.** A histogram shows whether data are **symmetric**, **right-skewed** (a long right tail; mean usually above the median) or **left-skewed**. A **box plot** shows the median, quartiles and outliers. A common rule flags a value as a potential **outlier** if it lies more than `1.5 × IQR` below `Q1` or above `Q3`. Outliers should be investigated, not automatically deleted: some are errors, others are the most interesting data points.

## Collecting data: samples and studies

We usually cannot measure the whole **population** of interest, so we study a **sample**. A number describing the population (such as the true mean) is a **parameter**; the matching number computed from a sample is a **statistic** used to estimate it.

The way the sample is chosen matters more than its size. Main sampling methods:

- **Simple random sample:** every group of `n` individuals is equally likely to be chosen. This is the gold standard that the mathematics below assumes.
- **Stratified sample:** split the population into groups (strata), such as age bands, and randomly sample within each. This guarantees each group is represented.
- **Convenience sample:** whoever is easy to reach. Fast, but often biased.

Common sources of **bias** (systematic error):

- **Selection bias:** the way people are chosen excludes or over-represents some groups (an online poll reaches only people who are online and interested).
- **Non-response bias:** the people who decline to answer differ from those who do.
- **Response bias:** question wording, social pressure or memory errors distort answers.

There are two main kinds of study:

- In an **observational study**, researchers record what happens without intervening.
- In an **experiment**, researchers assign treatments. In a **randomised controlled trial**, subjects are assigned at random to a treatment group or a control group. Randomisation balances, on average, all other factors between the groups, known and unknown. Blinding stops expectations from affecting results.

Only well-designed experiments can, on their own, support strong claims that one thing causes another.

## Sampling distributions and the central limit theorem

If you took many different random samples and computed the mean of each, the means would vary. The distribution of a statistic across all possible samples is its **sampling distribution**. Understanding it is what lets us measure uncertainty from a single sample.

For a sample mean `x̄` from a population with mean `μ` and standard deviation `σ`:

- the sampling distribution is centred at `μ` (the sample mean is unbiased);
- its standard deviation, called the **standard error**, is `SE = σ / sqrt(n)`;
- by the **central limit theorem**, it is approximately normal when `n` is large enough (a common rule of thumb is about 30 or more, unless the population is extremely skewed), whatever the shape of the population.

The `sqrt(n)` has an important consequence: to halve the standard error, you need four times as much data. If `σ = 15`, a sample of 100 gives `SE = 1.5`, and a sample of 400 gives `SE = 0.75`.

For a sample proportion `p̂`, the standard error is `sqrt(p(1 - p)/n)`, estimated in practice by plugging in `p̂`.

## Confidence intervals

A single estimate rarely equals the true value exactly. A **confidence interval** gives a range of plausible values:

`estimate ± (critical value) × (standard error)`

The "critical value × SE" part is the **margin of error**.

- For a proportion, a 95% interval is `p̂ ± 1.96 × sqrt(p̂(1 - p̂)/n)`. The 1.96 comes from the normal distribution: 95% of it lies within 1.96 standard deviations of the mean.
- For a mean with unknown population standard deviation, we use the sample's `s` and a slightly larger critical value from the **t-distribution** with `n - 1` degrees of freedom: `x̄ ± t* × s / sqrt(n)`. The t-distribution, published in 1908 by William Sealy Gosset under the pen name "Student", accounts for the extra uncertainty of estimating `σ`. For large samples `t*` is close to 1.96.

**What "95% confidence" means.** If we repeated the whole sampling process many times and built an interval each time, about 95% of those intervals would contain the true parameter. The 95% describes the reliability of the method: in the frequentist view the true value is fixed, and any one interval either contains it or not.

Wider intervals come from higher confidence levels (99% instead of 95%), more variable data, or smaller samples.

## Hypothesis tests

A **hypothesis test** asks whether data provide convincing evidence against a default claim.

1. State the **null hypothesis** `H0`, usually "no effect" or "no difference" (the coin is fair; the drug does nothing), and the **alternative** `H1` (the coin is biased; the drug has an effect).
2. Choose a **significance level** `α`, often 0.05, before looking at the data.
3. Compute a **test statistic** that measures how far the data are from what `H0` predicts, usually in standard errors: `z = (estimate - null value) / SE`.
4. Find the **p-value**: the probability, assuming `H0` is true, of getting a result at least as extreme as the one observed.
5. If `p ≤ α`, reject `H0` ("statistically significant"). Otherwise, do not reject it.

Like a trial, `H0` is presumed true unless the evidence is strong, and "not rejecting" does not prove `H0` true.

Two kinds of error are possible:

| | `H0` actually true | `H0` actually false |
|---|---|---|
| Reject `H0` | Type I error (false positive), probability `α` | Correct |
| Do not reject | Correct | Type II error (false negative) |

The **power** of a test is the probability of correctly rejecting a false `H0`. Larger samples give more power.

Cautions that every user of statistics should know:

- The p-value is **not** the probability that `H0` is true, and `1 - p` is not the probability the finding is real.
- **Statistically significant does not mean important.** With a huge sample, a tiny, practically meaningless difference can give a small p-value. Always report the size of the effect, ideally with a confidence interval.
- **Multiple testing:** if you run 20 independent tests at `α = 0.05` when nothing is going on, you expect about one false positive. Testing many things and reporting only the "significant" ones (sometimes called p-hacking) produces unreliable findings. Many statisticians recommend focusing on effect sizes, intervals and replication rather than a strict 0.05 cut-off.

## Correlation and causation

The **correlation coefficient** `r` measures the strength and direction of a *linear* relationship between two numerical variables. It ranges from -1 to 1:

- `r` near 1: strong positive linear relationship (as one rises, so does the other);
- `r` near -1: strong negative linear relationship;
- `r` near 0: no linear relationship (though there could be a curved one).

`r` has no units and is sensitive to outliers, so always plot a **scatter plot** first.

**Correlation does not imply causation.** Two variables can move together for reasons other than one causing the other:

- **Confounding:** a third variable drives both. Ice cream sales and drowning incidents both rise in summer; hot weather causes more swimming and more ice cream, not one causing the other.
- **Reverse causation:** the arrow points the other way. Do hospitals make people ill, since sick people are found in hospitals?

To establish causation, the strongest evidence is a randomised experiment. When experiments are impossible or unethical, researchers combine many observational studies, rule out confounders and look for a dose-response pattern and a plausible mechanism, as with the evidence linking smoking to lung cancer.

## Linear regression

**Simple linear regression** fits a straight line `ŷ = a + b x` to predict a response `y` from an explanatory variable `x`. The **least squares** line is the one that makes the sum of squared **residuals** (observed `y` minus predicted `ŷ`) as small as possible. Its slope and intercept are

`b = Σ(x - x̄)(y - ȳ) / Σ(x - x̄)^2` and `a = ȳ - b x̄`

Equivalently, `b = r × (s_y / s_x)`. The line always passes through the point `(x̄, ȳ)`.

The slope `b` is the predicted change in `y` per one-unit increase in `x`; the intercept `a` is the predicted `y` at `x = 0`.

**R²** (the square of `r` in simple regression) is the fraction of the variation in `y` explained by the line. `R² = 0.81` means the line accounts for 81% of the variation.

Check the fit with a **residual plot**: residuals should scatter randomly around zero. A curve or a funnel shape means a straight line is the wrong model. Beware of **extrapolation**, predicting far outside the range of the data, where the pattern may not hold.

Least squares is also the simplest case of "training a model by minimising a loss", the core idea of machine learning.

## Worked examples

**Example 1: summarising a small dataset.** Ten students report how many hours they slept: 4, 8, 6, 5, 3, 10, 6, 7, 5, 6.

1. Sorted: 3, 4, 5, 5, 6, 6, 6, 7, 8, 10.
2. Mean: sum is 60, so `x̄ = 60/10 = 6`. Median: the 5th and 6th values are both 6, so 6. Mode: 6.
3. Deviations from 6: -3, -2, -1, -1, 0, 0, 0, 1, 2, 4. Squares add up to `9 + 4 + 1 + 1 + 0 + 0 + 0 + 1 + 4 + 16 = 36`.
4. Sample variance `36/9 = 4`, so `s = 2` hours.
5. Using the median of each half: `Q1 = 5` (median of 3, 4, 5, 5, 6) and `Q3 = 7` (median of 6, 6, 7, 8, 10), so `IQR = 2`. The outlier fences are `5 - 3 = 2` and `7 + 3 = 10`; no value lies beyond them.
6. If one 6 were replaced by a typo of 40, the mean would jump to 9.4, but the median would stay 6, showing the median's robustness.

**Example 2: a confidence interval for a proportion.** In a random sample of 400 voters, 220 support a proposal. Estimate the population proportion with 95% confidence.

1. `p̂ = 220/400 = 0.55`.
2. `SE = sqrt(0.55 × 0.45 / 400) ≈ 0.0249`.
3. Margin of error: `1.96 × 0.0249 ≈ 0.049`.
4. Interval: `0.55 ± 0.049`, about 0.501 to 0.599. We are 95% confident that between about 50% and 60% of all voters support it.

**Example 3: testing a coin.** A coin lands heads 60 times in 100 tosses. Is it biased? Use `α = 0.05`.

1. `H0: p = 0.5`; `H1: p ≠ 0.5` (two-sided).
2. Under `H0`, `SE = sqrt(0.5 × 0.5 / 100) = 0.05`.
3. Test statistic: `z = (0.60 - 0.50)/0.05 = 2.0`.
4. Two-sided p-value from the normal approximation: `2 × P(Z > 2) ≈ 0.046`. Just below 0.05, so we would reject `H0`.
5. A note of caution: the exact binomial calculation gives a two-sided p-value of about 0.057, just above 0.05. When a result sits this close to the cut-off, the conclusion depends on the method, which is a reminder not to treat 0.05 as a magic line. The honest summary is "some evidence of bias, not conclusive".

**Example 4: fitting a regression line.** Six students' weekly study hours `x` and test scores `y`: (1, 52), (2, 55), (3, 61), (4, 64), (5, 68), (6, 71).

1. Means: `x̄ = 3.5`, `ȳ = 371/6 ≈ 61.83`.
2. `Σ(x - x̄)^2 = 17.5` and `Σ(x - x̄)(y - ȳ) = 68.5`.
3. Slope `b = 68.5 / 17.5 ≈ 3.914` points per hour; intercept `a = 61.83 - 3.914 × 3.5 ≈ 48.13`.
4. Line: `ŷ = 48.13 + 3.91x`. Correlation `r ≈ 0.995`, so `R² ≈ 0.99`.
5. Prediction for 7 hours: `48.13 + 3.914 × 7 ≈ 75.5`, a mild extrapolation. Predicting 30 hours (about 165 points) would be absurd, showing the danger of extrapolating.
6. These are observational data: motivated students may both study more and score higher, so the slope alone does not prove a causal effect.

## Common mistakes

- Believing a bigger sample automatically fixes a biased sampling method.
- Saying "there is a 95% chance the true value is in this interval" as a frequentist statement; the 95% describes the method.
- Reading a p-value as the probability that the null hypothesis is true.
- Treating "not significant" as proof of no effect.
- Confusing statistical significance with practical importance.
- Concluding causation from correlation in observational data.
- Extrapolating a regression line far beyond the observed range.

## Key terms

- **Population and sample**: the whole group of interest, and the part of it actually observed.
- **Median**: the middle value of sorted data; robust to outliers.
- **Standard deviation**: a measure of the typical distance of values from the mean.
- **Randomised controlled trial**: an experiment where subjects are randomly assigned to treatment or control.
- **Standard error**: the standard deviation of a statistic's sampling distribution, such as `σ/sqrt(n)` for a mean.
- **Central limit theorem**: sample means are approximately normally distributed for large samples.
- **Confidence interval**: a range of plausible values for a parameter, built by a method with a stated success rate.
- **Null hypothesis**: the default claim (often "no effect") that a test tries to find evidence against.
- **p-value**: the probability, assuming the null hypothesis, of results at least as extreme as those observed.
- **Correlation coefficient**: `r`, the strength and direction of a linear relationship, between -1 and 1.
- **Confounding variable**: a third variable that influences both variables being studied.
- **Least squares regression**: fitting a line by minimising the sum of squared residuals.

## Check yourself

1. Find the mean and median of 2, 3, 3, 4, 100. Which better describes a typical value?
Answer: Mean `112/5 = 22.4`; median 3. The median, because the value 100 pulls the mean far from most of the data.

2. A population has `σ = 20`. What is the standard error of the mean for samples of 25? Of 100?
Answer: `20/5 = 4` and `20/10 = 2`.

3. About how large a random sample gives a 95% margin of error of 3 percentage points for a proportion near 50%?
Answer: Solve `1.96 × sqrt(0.25/n) = 0.03`: `n ≈ 1067`, so roughly 1,100 people.

4. A study reports `p = 0.03`. A friend says "so there is a 3% chance the result is a fluke". What is wrong?
Answer: The p-value is the probability of data this extreme if the null hypothesis were true, not the probability that the null hypothesis is true or that the result is a fluke.

5. Towns with more fire engines at a fire tend to have more damage. Should we send fewer engines?
Answer: No. Bigger fires cause both more engines and more damage: fire size is a confounder.

6. What does a regression slope of 2.5 mean if `x` is advertising spend in thousands and `y` is sales in thousands?
Answer: Each extra 1,000 spent on advertising is associated with about 2,500 more in predicted sales (an association, not necessarily a cause).

7. A survey on a fitness website finds that 80% of respondents exercise daily. Can we conclude that 80% of adults exercise daily?
Answer: No. It is a self-selected, convenience sample of people interested in fitness, so it suffers from selection bias.

## Sources and further reading
- [OpenIntro Statistics](https://www.openintro.org/book/os/): chapters on summarising data, study design, foundations of inference, inference for proportions and means, and linear regression.
- [MIT OpenCourseWare](https://ocw.mit.edu): 18.05 Introduction to Probability and Statistics for confidence intervals, hypothesis testing and regression with problem sets.
- [English Wikipedia](https://en.wikipedia.org): articles "Confidence interval", "p-value", "Correlation does not imply causation", "Simpson's paradox" and "Student's t-distribution".
