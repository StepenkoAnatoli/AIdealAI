# Hunger warnings with archived economic and agricultural data

**Did the extra data help?** In the 2021–2024 comparison, the blended model found 27 of 50 eligible increases in undernourishment. The previous model found 24. A fixed rule using the same economic and agricultural signals also found 27. The advantage over the previous model is uncertain. The test does not establish that learning adds value over a simpler rule.

[Open the offline dashboard](https://github.com/StepenkoAnatoli/AIdealAI/raw/refs/heads/main/world.html) by saving the HTML file and opening it locally. Under **Hunger warnings**, change the share of records reviewed or the size of the rise. The separate coverage experiment below keeps both settings fixed so its tradeoff stays comparable.

[Test the warnings on CPU or GPU](STABILITY.md). The follow-up checks repeated training, changes in published outcomes and a fixed comparison awaiting 2025 data.

## Same records, same budget

One record is an economy and year. The main event is a rise of at least one percentage point in the published prevalence of undernourishment from the preceding year. Each method flags 20% of the eligible records per year, rounded up. This produced 131 flags across 646 records. Missing outcomes remain unverified. Fractional results average ties at the cutoff.

| Method | Found | Missed | False alarms | Unverified flags |
| --- | ---: | ---: | ---: | ---: |
| Previous model | 24 | 26 | 98 | 9 |
| Highest reported hunger | 25 | 25 | 94 | 12 |
| Last change | 21.78 | 28.22 | 100.22 | 9 |
| Fixed pressure rule | 27 | 23 | 90 | 14 |
| Context model | 27 | 23 | 93 | 11 |
| Blended model | 27 | 23 | 90 | 14 |

The blended model found 54% of eligible increases. Of the 117 flags with known outcomes, 23% were correct. The three additional catches versus the previous model had a descriptive 95% interval from −4 to +10. The difference versus the highest-burden rule was +2 with an interval from −11 to +14. Intervals use 2,000 paired resamples of economy-level contributions, with the original flags fixed. They omit uncertainty from refitting, simultaneous shocks, repeated experiments and later revisions.

| Target year | Last hunger data | Events | Previous | Highest burden | Blended |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2021 | 2018 | 15 | 3 | 5 | 5 |
| 2022 | 2019 | 14 | 7 | 7 | 7 |
| 2023 | 2020 | 10 | 7 | 6 | 7 |
| 2024 | 2021 | 11 | 7 | 7 | 8 |

The benefit depends on the definition. With a half-point threshold at the same 20% review budget, the old model found 44 of 100 cases and the new model found 43. With a two-point threshold the new model found 17 of 22, compared with 15 previously. In the five-fold check that excludes each economy from its model's training, the blended model found 31 of 50. This is a sensitivity check on the same years. All nine budget/threshold combinations and the fold check are in [hunger.json](hunger.json).

## Who gets left out?

The follow-up [Review gaps experiment](REACH.md) tests nine approaches to this question and shows what happens when the review budget changes.

The main pool requires four consecutive reported hunger values. Fourteen additional rises occurred outside this pool. We tested reserving some of the existing slots for places without adequate hunger data, using a model trained only on the seven derived signals and their missingness indicators. A place needs at least three observed signals to qualify. Each year, round the reserve down and return unused seats to the main pool.

| Reviews moved | Found in main pool | Found outside | Total found / 64 | Missed | False alarms | Unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 27 | 0 | 27 | 37 | 90 | 14 |
| 12 | 25 | 2 | 27 | 37 | 87 | 17 |
| 24 | 24 | 5 | 29 | 35 | 81 | 21 |

This exploratory test followed inspection of the main results. Cases with missing histories may differ systematically from those used to train the model. The extra two confirmed detections came with seven additional unverified flags. We do not know how many of those flags would have been false alarms. A decline in the number of confirmed false alarms alone is weak evidence.

## What changed

The [previous test](REPLAY.md) estimated risk from four annual public indicators. The new test uses the most recent hunger level, three annual changes and seven signals from the same historical releases.

| Input | Transformation before fitting |
| --- | --- |
| [Consumer price inflation](https://data.worldbank.org/indicator/FP.CPI.TOTL.ZG) | Annual inflation centered on 4 and scaled by 8. This is general inflation, not local food prices. |
| [Real GDP per capita growth](https://data.worldbank.org/indicator/NY.GDP.PCAP.KD.ZG) | Negative growth divided by 4 |
| [Cereal yield](https://data.worldbank.org/indicator/AG.YLD.CREL.KG) | Fractional loss relative to the prior three-year mean, multiplied by 5 |
| [Food production index](https://data.worldbank.org/indicator/AG.PRD.FOOD.XD) | Same comparison, multiplied by 10 |
| [Refugees by origin](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SM.POP.REFG.OR) and [population](https://data.worldbank.org/indicator/SP.POP.TOTL) | Two signals, the annual change in refugees per thousand residents and the log of one plus the ratio per hundred. National aggregates only. |
| [Real GDP per capita at purchasing power parity](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD) | Log of 7,000 divided by the reported level. Reference price years can differ across releases. |

Inflation, negative growth and the change in refugee ratios use the inverse hyperbolic sine. Signals are clipped to ±3. Missing signals contribute zero to the pressure rule and have separate missingness flags in the regressions. The scales and mixing weights are design choices, not economic or humanitarian thresholds. These variables are proxies. They do not show that a particular factor caused a shortage.

- **Context model.** Fit penalized logistic regression within each previous year's archive. Each training window reproduces the release's reporting delay separately by indicator. Numerator and denominator for refugee ratios use matching years. No future values fill gaps.
- **Pressure rule.** Sum the mean price and income-growth signals, mean agricultural signals, both displacement signals and the income-level signal. Combine its percentile rank at 35% with the last hunger level's percentile at 65%.
- **Blended model.** Average the context model's percentile rank and the pressure rule's score. These are ordering scores, not calibrated probabilities.

## How the design was chosen

We developed the two learned candidates on 2016–2020. Scoring against revised outcomes, the blend found 42 of 71 events, the context model 37 and the old model 34. To check whether the choice depended on later revisions, we repeated selection with only outcomes visible by December 2020. On 2016–2018 the blend found 14 of 25 versus 12 for the context model. The highest-burden benchmark found 17. The reproduction script uses the earlier comparison to choose between the two learned candidates and keeps the simple rules visible.

We kept the blend fixed for the later comparison, refitting the regression separately within each archive. The project had already studied 2021–2024 with the older model. This is retrospective testing. A future evaluation should register the review capacity and threshold, record all forecasts before releases, then score both initial and revised outcomes. These annual data have substantial delays. The model is unsuitable for directing aid, assigning responsibility or classifying famine.

## Reproduction and sources

Run from the repository root with Python 3.10+ and NumPy 1.24+. The dashboard reads both the existing archive report and the new food report.

```sh
python3 world/hunger.py --development-only
python3 world/hunger.py
python3 world/forecast.py --out world.html
python3 -m unittest discover -s world -v
```

The optional `python3 world/crosscheck.py` compares both studies with a second solver using scikit-learn. This experiment runs on CPU. The original single-release Colab notebook is a separate exercise.

Adapted from [World Development Indicators archives](https://datatopics.worldbank.org/world-development-indicators/wdi-archives.html), World Bank, IMF, FAO, UNHCR and other underlying agencies under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [World Bank terms](https://data.worldbank.org/summary-terms-of-use). No endorsement is implied. Nine workbooks from 2015–2023 supply 223,670 additional values. The [CSV files](context) keep a common economy roster, round to three decimals and preserve absent values as blanks. The [manifest](sources.json) contains the original links and checksums. The generator now also extracts the separate 2024 panel for the delayed-outcome comparison. Given the 2015–2024 ZIP files and a fresh output directory, use `python3 world/context_data.py INPUT_DIRECTORY OUTPUT_DIRECTORY` to rebuild the panel. The outcome series is the same [FAO undernourishment indicator](https://data.worldbank.org/indicator/SN.ITK.DEFC.ZS) used in the previous experiment. Its low reporting floor and historical revisions limit interpretation.
