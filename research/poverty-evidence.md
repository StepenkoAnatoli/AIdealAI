# What real poverty programmes achieved, and how to use it

Read on 21 December 2026. Three pooled sources on giving money or a full support package to
people in poverty, with their uncertainty, and how AIdealAI's simulation could be compared with
them. The villages are fictional: a match would not prove a policy works, and a mismatch is a
reason to look at the assumptions.

## The evidence

### 1. Unconditional cash

Crosta, Karlan, Ong, Rüschenpöhler and Udry,
[working paper WP-24-21](https://www.ipr.northwestern.edu/documents/working-papers/2024/wp-24-21.pdf)
(2024 version). The [August 2026 revision](https://www.nber.org/papers/w32779) reports 115 studies, 72 programs and 13 outcomes. Keep the older estimates below tied to the original version. A Bayesian meta-analysis of 114 studies of 72 randomised programmes in 34 low-
and middle-income countries. Money is in 2010 US dollars at purchasing power parity. Brackets are
the paper's 95% credibility intervals.

| Outcome | Effect per $100 given in total |
| --- | ---: |
| Household consumption, a month | +$2.8 (2.0 to 3.6) |
| Income, a month | +$1.4 (1.0 to 1.9) |
| Assets | +$19.4 (12.4 to 26.7) |
| Food security | +0.03 SD (0.02 to 0.04) |
| School enrolment | +0.9 points (0.5 to 1.4) |
| Taking part in work | +0.8 points (0.4 to 1.3) |

- While payments are still arriving, each $100 of monthly payment goes with **$69 more monthly
  consumption (51 to 88)**. For one lump sum it is $2.2 a month per $100 (1.2 to 3.2), mostly
  measured 12 to 48 months later.
- Cash did not reduce work on average. The estimate is a small rise.

### 2. A full package

Carter, Jee, Karlan and Premand (2026), *Doing Better at Doing Good*,
[NBER 35991](https://www.nber.org/papers/w35991),
[World Bank text](https://documents1.worldbank.org/curated/en/099238110302624489/pdf/IDU-48060103-2448-48b5-889b-1078d2814e67.pdf).
49 studies, 81 programme versions, 26 countries. A programme had to combine at least three of:
consumption support, help with saving, skills training, coaching and a lump sum. Money is in 2020
US dollars at purchasing power parity.

| Outcome | Average effect |
| --- | ---: |
| Household consumption, a month | +$38 (11% of the comparison group's median) |
| Income, a month | +$28 (15%) |
| Savings | +$55 (5 to 104), or +$30 (14 to 46) without Ethiopia |
| Assets | +$282 |
| Food security | +0.20 SD |
| Mental health | +0.10 SD |
| Women's agency | +0.09 SD |
| Benefit for each $1 of cost | $4.34; from 2016 on $5.39 (3.80 to 7.00), earlier $2.89 (1.57 to 4.27) |

- **The spread is as large as the average.** Consumption effects vary between studies with a
  standard deviation of $37 around the mean of $38. Some versions did slightly worse than
  nothing and some gained over $100.
- Programmes with large transfers had bigger effects but were not better value for money.
- Appendix tables A.3–A.4 give intervals for monthly consumption [29,47], income [21,35],
  assets [167,403], food security [0.13,0.26], mental health [0.07,0.13] and agency [0.05,0.14].
  Figure 9 gives 4.34 [2.94,5.76] under estimated persistence. Alternative assumptions give 2.51 and 9.55.

### 3. The same package in six countries

Banerjee and colleagues (2015), *Science*,
[paper](https://economics.mit.edu/sites/default/files/2022-08/science.1260799.pdf). Randomised
trials with 10,495 households in Ethiopia, Ghana, Honduras, India, Pakistan and Peru.

- Consumption rose 0.12 SD (standard error 0.02), about 5% at the end of the programme.
- Food security rose about 0.11 SD at both follow-ups.
- **It did not pay off everywhere.** Benefits were 133% to 433% of cost in five countries and
  −198% in Honduras.

## What these numbers cannot say

- They are averages for particular low- and middle-income countries, not a law. They say nothing
  direct about Israel or another rich country.
- Follow-up past four years is rare, so lasting effects are uncertain.
- The pooled comparisons between kinds of programme are descriptive. Programmes were not
  randomly given their designs, so "large transfers did X" is not proof that size caused X.
- The sources overlap: the pooled package review also uses the six-country study (its Honduras and
  Ethiopia results are discussed there). Do not count them as independent support.
- An effect in SD depends on how varied the group was. Do not turn it into meals.
- Two of the three are working papers and may change.

## How the simulation could be compared

This is a proposal. **Nothing here has been run, and no simulation parameter was changed.** The
income rules in `android/src/Civilization.java` and `Economy.java` are invented numbers.

1. **Same people, with and without.** Run each world twice with the same seed, once with no
   transfer and once with it. Use at least 200 seeds. The difference is the simulated effect.
2. **Compare shares, not coins.** Simulation money has no exchange rate to dollars, so use:

| Check | Simulated number | Evidence range |
| --- | --- | --- |
| Spending while payments continue | extra spending ÷ money received in the same period | 0.51 to 0.88 |
| Lasting effect of one payment | extra monthly spending 1 to 4 years later ÷ payment | 0.012 to 0.032 |
| Work | change in the share who work | not a fall on average: +0.4 to +1.3 points per $100 |
| Food | change in missed meals | direction only: fewer |
| Spread between worlds | SD of the effect ÷ mean effect | near 1 for the package |

3. **Say what happened.** Report inside, above or below the range. Investigate differences without assuming bias. First map simulation units to PPP dollars, households, intervention and duration.
4. **Fix the test before tuning.** If parameters are ever adjusted to these ranges, use some rows
   to adjust and keep the others to check. A row used for tuning is no longer evidence.
5. **Keep the harm rule.** Report the worst-off group and any village that lost, not only the
   average. Honduras is the real example of why.

Variation across studies reflects different settings. Compare across scenarios and report random seed noise separately.

## Wording for the app

- Good: "In this fictional world the payment raised spending by X. Real programmes in low- and
  middle-income countries averaged Y, and results varied a lot."
- Not allowed: "This shows cash ends poverty", or a real percentage given as the forecast for a
  village or a country.

## Licence

Only facts are cited here, in our own words. The texts read did not state a licence that lets this
project copy tables, figures or data, so none were copied. Check before importing any dataset.
