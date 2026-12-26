---
title: Advanced Statistics for Psychology
subject: 0313/research-methods-in-psychology
order: 2
levels: [6, 7]
sources: [openintro-statistics, wikipedia-en, wikibooks]
further_reading: [arxiv]
---
# Advanced Statistics for Psychology

Lesson 1 introduced means, standard deviations, p-values and the replication crisis. This lesson goes one level deeper, to the tools a final-year undergraduate or master's student actually uses to analyse and plan studies. It shows that t-tests, ANOVA and regression are one model, the **general linear model**; explains effect sizes, confidence intervals and statistical power; introduces **multilevel models** for data where observations are grouped; sets out the basics of **Bayesian inference**; and ends with the common misuses, such as p-hacking, that helped cause the replication crisis.

## One model: the general linear model

Most analyses taught as separate tests are the same equation:

`y = b0 + b1*x1 + b2*x2 + ... + e`

Here `y` is the outcome, the `x` values are predictors, the `b` values are coefficients estimated from the data (usually by **least squares**, which makes the sum of squared residuals as small as possible), and `e` is the residual, the part of each person's score the model does not explain.

- **Simple regression**: one continuous predictor, such as hours of sleep predicting a memory score. `b1` is the expected change in `y` for one more unit of `x`.
- **Two-group comparison (independent t-test)**: code group membership as a **dummy variable**, `x = 0` for control and `x = 1` for treatment. Then `b0` is the control mean and `b1` is the difference between the group means. The t-test on `b1` is exactly the independent-samples t-test.
- **One-way ANOVA**: with k groups, use k - 1 dummy variables. The ANOVA F-test asks whether all the group dummies together explain more variance than chance. With two groups, `F = t^2`.
- **Factorial ANOVA and interactions**: add a product term `x1*x2`. Its coefficient tells you whether the effect of one predictor depends on the level of the other.
- **ANCOVA**: add a continuous covariate (such as a pre-test score) to a group comparison, which can reduce residual variance and so increase power.

**R squared** is the share of variance in `y` the model explains: `R^2 = 1 - SS_residual / SS_total`. In ANOVA language, the between-groups sum of squares divided by the total sum of squares is called eta squared; for a one-way design they are the same number.

The general linear model assumes that residuals are independent of one another, have roughly constant variance, and (for exact small-sample p-values) are roughly normal. The most consequential assumption in psychology is usually **independence**, which fails whenever the same person, class or stimulus contributes several observations. That is the reason for multilevel models below. Logistic and Poisson regression, for binary and count outcomes, are **generalised** linear models.

## Effect sizes and confidence intervals

A p-value mixes two things: how big the effect is and how much data you have. An **effect size** separates out the first.

- **Cohen's d** for two groups: `d = (mean1 - mean2) / s_pooled`, where `s_pooled = sqrt(((n1 - 1)s1^2 + (n2 - 1)s2^2) / (n1 + n2 - 2))`. In small samples d is slightly biased upwards; **Hedges' g** applies a small correction.
- **Pearson's r** for two continuous variables; `r^2` is the share of variance shared. Converting between them for equal groups: `d = 2r / sqrt(1 - r^2)`. So r = 0.1 corresponds to d of about 0.20, r = 0.3 to about 0.63 and r = 0.5 to about 1.15.
- **R^2** and **eta squared** for models with several predictors.

Jacob Cohen's labels (d of 0.2 small, 0.5 medium, 0.8 large) were meant as a last resort when nothing better is known. A better benchmark is the size of effects that matter in context, or typical effects in the same literature.

A **95% confidence interval** comes from a procedure that, across many repeated studies, would capture the true value 95% of the time. It does *not* mean there is a 95% probability that the true value lies in this particular interval; that is a Bayesian statement (see below). Intervals are most useful for showing **precision**: a wide interval that spans both trivial and large effects says the study cannot tell them apart, whatever the p-value.

## Statistical power

**Power** is the probability that a study detects an effect of a given size if it really exists. It depends on four quantities, and fixing any three determines the fourth: the true effect size, the sample size, the significance level (alpha) and power itself. Convention aims for 80% or 90% power.

Required sample size per group for a two-sided independent t-test at alpha = 0.05:

| True effect (d) | 80% power | 90% power |
|---|---|---|
| 0.2 | 394 | 527 |
| 0.5 | 64 | 86 |
| 0.8 | 26 | 34 |

Psychology has known for decades that typical power is low. Cohen (1962) estimated that studies in the *Journal of Abnormal and Social Psychology* had a median power of about 0.46 to detect a medium effect. Peter Sedlmeier and Gerd Gigerenzer (1989) repeated the exercise on the 1984 volume of the same journal's successor and found about 0.37: no improvement. Katherine Button and colleagues (2013) estimated a median power of about 21% across 49 neuroscience meta-analyses.

Low power does more harm than missing real effects. Andrew Gelman and John Carlin (2014) described two further errors. A **Type M (magnitude) error** occurs because, in an underpowered study, only overestimates are large enough to reach significance, so published significant effects are inflated. A **Type S (sign) error** is a significant result in the wrong direction. Worked example 3 below shows both by simulation.

Good practice is to justify sample size from a **smallest effect size of interest** or from realistic prior estimates, not from the large effect reported in one striking original study, which is likely to be inflated. Where data arrive over time, **sequential designs** with pre-specified interim looks and corrected thresholds let a study stop early without inflating false positives.

## Multilevel models

Psychological data are often **nested**: pupils within classes, repeated trials within participants, therapy clients within therapists. Observations in the same cluster resemble each other, so they carry less independent information than their number suggests. Treating them as independent makes standard errors too small and p-values too optimistic.

The **intraclass correlation (ICC)** is the share of total variance that lies between clusters. For a design with m observations per cluster, the **design effect** is `1 + (m - 1) * ICC`, and the **effective sample size** is the total number of observations divided by the design effect.

A **multilevel (mixed-effects) model** handles nesting by giving each cluster its own deviation from the overall estimate:

- A **random intercept** lets each cluster (say, each participant) have its own baseline.
- A **random slope** lets the effect of a predictor (say, the experimental condition) vary across clusters.
- **Partial pooling**: each cluster's estimate is pulled towards the overall mean, more strongly when that cluster has little data. This usually predicts new data better than either analysing clusters separately or ignoring them.

A special problem arises in experiments with **stimuli**, such as words or faces. Herbert Clark (1973) warned of the "language-as-fixed-effect fallacy": generalising to all words when only participants were treated as random. Charles Judd, Jacob Westfall and David Kenny (2012) showed that ignoring stimulus variability in social psychology can inflate false-positive rates badly. Models with **crossed random effects** for participants and stimuli address this. Dale Barr and colleagues (2013) recommended including the maximal random-effects structure the design justifies; others have argued this can cost power and fail to converge, so the best structure remains a matter of judgement. The R package lme4 is a standard tool.

## Bayesian inference basics

Frequentist methods ask how surprising the data would be under a hypothesis. **Bayesian** methods use probability for beliefs about the parameters themselves, through Bayes' theorem:

`posterior is proportional to likelihood x prior`

- The **prior** expresses what is plausible before the data.
- The **likelihood** expresses how probable the observed data are for each possible parameter value.
- The **posterior** combines them. A 95% **credible interval** contains the parameter with 95% probability, *given the model and prior*.

A simple case: estimating a proportion with a Beta prior. If the prior is `Beta(a, b)` and you observe k successes in n trials, the posterior is `Beta(a + k, b + n - k)`. A uniform prior is `Beta(1, 1)`.

For comparing hypotheses, the **Bayes factor** is the ratio of how well each hypothesis predicted the data: `BF10 = P(data | H1) / P(data | H0)`. A BF10 of 3 means the data were three times more probable under H1. Unlike a p-value, a Bayes factor can provide evidence *for* a null hypothesis. Its weakness is sensitivity to the prior under H1: a very wide prior spreads predictions thinly and penalises H1, so results should be reported with a check of how they change under reasonable alternative priors.

Bayesian methods do not cure bad design: flexible priors and models can be "hacked" too, so Bayesian analyses should also be planned in advance.

## Common misuses

- **p-hacking.** Joseph Simmons, Leif Nelson and Uri Simonsohn's "False-positive psychology" (2011) simulated common flexible choices: two correlated outcome measures, adding 10 more participants per group if the first test was not significant, adding a covariate, and dropping one of three conditions. Each alone raised the false-positive rate above the nominal 5%; all four together raised it to about 61%. Andrew Gelman and Eric Loken called the subtler version, where no one consciously tries several analyses but choices still depend on the data, the **garden of forking paths**.
- **Uncorrected multiple comparisons.** With k independent tests at alpha = 0.05 and no real effects, the chance of at least one false positive is `1 - 0.95^k`: about 0.23 for 5 tests and 0.64 for 20.
- **Treating p = 0.049 and p = 0.051 as different worlds.** The American Statistical Association's 2016 statement (by Ronald Wasserstein and Nicole Lazar) warned that scientific conclusions should not rest only on whether p passes a threshold. Proposed responses differ: 72 authors led by Daniel Benjamin (2018) argued for p < 0.005 for claims of new discoveries; Valentin Amrhein, Sander Greenland and Blakeley McShane (2019), with more than 800 signatories, argued for retiring "statistical significance" altogether. This is an active debate, not a settled rule.
- **Reporting errors.** Michèle Nuijten and colleagues (2016) used the program statcheck on more than 250,000 p-values from eight psychology journals; about half the papers with significance tests contained at least one p-value inconsistent with its test statistic, and about one in eight a "gross" inconsistency that could change the conclusion.
- **Comparing significance instead of testing the difference.** "Significant in group A, not in group B" does not show that A and B differ; test the interaction.
- **Ignoring dependence** in nested data (see above), and **dichotomising** continuous variables (for example by median split), which throws away information and power.

## Worked examples

**Example 1: A t-test, a regression and an ANOVA are one analysis.** Control scores: 3, 5, 6, 4, 7, 5. Treatment scores: 6, 8, 5, 7, 9, 7.

1. Means: control 30 / 6 = 5; treatment 42 / 6 = 7.
2. Sums of squared deviations: control (4 + 0 + 1 + 1 + 4 + 0) = 10; treatment (1 + 1 + 4 + 0 + 4 + 0) = 10.
3. Pooled variance = (10 + 10) / (6 + 6 - 2) = 2, so s_pooled = 1.414.
4. Standard error of the difference = 1.414 x sqrt(1/6 + 1/6) = 0.816. t = 2 / 0.816 = 2.449 on 10 degrees of freedom; two-sided p = 0.034.
5. Regression with x = 0 for control and 1 for treatment gives b0 = 5 and b1 = 2: the control mean and the difference. Its t for b1 is the same 2.449.
6. ANOVA: grand mean 6; between-groups SS = 6 x (1 + 1) = 12; within-groups SS = 20; F = (12 / 1) / (20 / 10) = 6.0 = 2.449^2, same p = 0.034. R^2 = eta squared = 12 / 32 = 0.375.
7. Effect size: d = 2 / 1.414 = 1.41. 95% CI for the difference: 2 +/- 2.228 x 0.816 = 0.18 to 3.82. The interval is very wide: with 6 per group, the data are compatible with a tiny or a huge effect.

**Example 2: Planning power.** You expect d = 0.5.

1. From the table, 64 per group gives 80% power (computed exactly: 63.8, rounded up).
2. With only 20 per group, power is about 0.34: a real medium effect is missed two times in three.
3. If the true effect is d = 0.2, you need 394 per group for 80% power.

**Example 3: Type M and Type S errors by simulation.** Simulate 200,000 studies with a true d = 0.2 and 20 participants per group.

1. About 9.4% reach p < 0.05 (the power).
2. Among significant results in the correct direction, the average observed d is about 0.80: four times the true effect.
3. About 5% of significant results point in the wrong direction.
4. Lesson: in a small study, a significant result does not mean the estimate is accurate.

**Example 4: Design effect.** A school study has 20 classes of 25 pupils (500 pupils) and ICC = 0.2.

1. Design effect = 1 + (25 - 1) x 0.2 = 5.8.
2. Effective sample size = 500 / 5.8 = about 86 independent pupils.
3. With ICC = 0.05 the design effect is 2.2 and the effective size about 227. Even small ICCs matter when clusters are large.

**Example 5: Bayes and p-values can disagree.** In a discrimination task, a participant identifies 61 of 100 trials correctly. Chance is 0.5.

1. Exact two-sided binomial test: p = 0.035, "significant".
2. Bayesian estimate with a uniform Beta(1, 1) prior: posterior Beta(62, 40), mean 62 / 102 = 0.608, 95% credible interval about 0.51 to 0.70.
3. Bayes factor comparing H1 (any rate, uniform prior) with H0 (rate exactly 0.5): BF10 = about 1.4. The data are barely more probable under H1 than H0.
4. The p-value says the result would be unusual under chance; the Bayes factor says the data do not favour this particular H1 much, because H1 spread its predictions across every rate from 0 to 1. A narrower, theory-based prior would give a different BF, which is why priors must be justified.

## Common mistakes

- Thinking ANOVA, t-tests and regression are unrelated techniques.
- Reporting a p-value with no effect size or interval.
- Reading a 95% confidence interval as "95% probability the true value is inside this interval".
- Basing a power analysis on the effect size from one small, published study.
- Analysing repeated trials or clustered pupils as if every observation were independent.
- Treating a Bayes factor as prior-free, or a Bayesian analysis as immune to flexible choices.
- Concluding that two groups differ because one test is significant and the other is not.

## Key terms

- **General linear model**: the model `y = b0 + b1*x1 + ... + e`, which includes t-tests, ANOVA and regression.
- **R squared**: share of outcome variance explained by a model.
- **Cohen's d**: difference between means in pooled standard deviation units.
- **Confidence interval**: interval from a procedure that captures the true value in a stated share of repeated samples.
- **Statistical power**: probability of detecting an effect of a given size if it exists.
- **Type M / Type S error**: exaggerated magnitude or wrong sign among significant results.
- **Intraclass correlation**: share of variance between clusters.
- **Design effect**: factor by which clustering inflates variance compared with independent observations.
- **Posterior distribution**: beliefs about a parameter after combining prior and data.
- **Bayes factor**: ratio of how well two hypotheses predicted the observed data.
- **p-hacking**: trying analyses until one reaches significance and reporting that one.

## Check yourself

1. In a regression with a 0/1 dummy for group, what do b0 and b1 mean?
Answer: b0 is the mean of the group coded 0; b1 is the difference between the two group means.

2. With two groups, how are the ANOVA F and the t statistic related?
Answer: F equals t squared, and the p-values are identical.

3. Roughly how many participants per group are needed for 80% power to detect d = 0.5 in a two-sided t-test at alpha 0.05?
Answer: About 64 per group.

4. Why do underpowered studies that reach significance tend to overestimate effects?
Answer: Only estimates that happen to be much larger than the true effect cross the significance threshold, so the significant ones are inflated (Type M error).

5. A study has 30 clusters of 10 people with ICC = 0.1. What is the design effect and effective sample size?
Answer: Design effect = 1 + 9 x 0.1 = 1.9; effective sample size = 300 / 1.9, about 158.

6. A Beta(1, 1) prior is updated with 7 successes in 10 trials. What is the posterior, and its mean?
Answer: Beta(8, 4), with mean 8 / 12, about 0.67.

7. What false-positive rate did Simmons, Nelson and Simonsohn find when four flexible choices were combined?
Answer: About 61%, instead of the nominal 5%.

## Sources and further reading

- [OpenIntro Statistics](https://www.openintro.org/book/os/): free textbook chapters on inference for means, regression and multiple regression.
- [English Wikipedia](https://en.wikipedia.org): articles on the general linear model, effect size, statistical power, multilevel models, Bayes factors and data dredging, with references to the original papers.
- [arXiv](https://arxiv.org): "Fitting Linear Mixed-Effects Models using lme4" by Bates, Maechler, Bolker and Walker (arXiv:1406.5823), and "Bayesian Workflow" by Gelman and colleagues (arXiv:2011.01808).
- [Wikibooks](https://en.wikibooks.org): free books on statistics and on using R for analysis.
