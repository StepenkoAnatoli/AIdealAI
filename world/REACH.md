# Who gets missed when hunger data are missing?

[Download the dashboard](https://github.com/StepenkoAnatoli/AIdealAI/raw/refs/heads/main/world.html) and open **Review gaps**. Choose a method, budget and minimum rise. Try asking “How many false alarms in 2022?” or “Who was left out?” The dashboard works offline.

## What changed

The [original model](HUNGER.md) requires four consecutive hunger observations. In 2021–2024, that excluded 14 of 64 documented annual increases of at least one percentage point in reported undernourishment. Across four years, 147 additional economy-year records had at least three usable economic, agricultural or displacement signals. Only 48 of those records had known outcomes. The wider pool included all 14 documented increases.

**The result depends on the budget.** At 67 reviews, the new services model retained every confirmed hit of the original and found three more. The simple pressure rule matched its total. At 131 reviews, the existing 20% reserve found one more than the services model. The original remains the default in the main hunger test.

| Reviews | Method | Found out of 64 | Newly caught | Lost | False alarms | Unknown |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 67 | Original | 14 | 0 | 0 | 46 | 7 |
| 67 | 20% reserve | 16 | 2 | 0 | 42 | 9 |
| 67 | Services | 17 | 3 | 0 | 42 | 8 |
| 67 | Pressure rule | 17 | 3 | 0 | 41 | 9 |
| 131 | Original | 27 | 0 | 0 | 90 | 14 |
| 131 | 20% reserve | 29 | 5 | 3 | 81 | 21 |
| 131 | Services | 28 | 4 | 3 | 85 | 18 |
| 131 | Pressure rule | 29 | 5 | 3 | 79 | 23 |
| 131 | Regression | 28 | 4 | 3 | 81 | 22 |
| 131 | Trees + regression | 28 | 4 | 3 | 79 | 24 |
| 131 | Pooled regressions | 28 | 7 | 6 | 83 | 20 |
| 131 | Pooled trees + regression | 24 | 6 | 9 | 86 | 21 |

Newly caught and lost refer to *all* changed flags relative to the original, including swaps within the original group. For example, pooled regressions found six cases without histories plus one other new case. They also dropped six confirmed cases. A lower count of false alarms can simply mean more unknown outcomes.

## Reading uncertainty

With 67 reviews, the observed difference for Services was +3. If every unverified outcome were resolved, that difference could range from +1 to +6. With 131 reviews the corresponding range was −1 to +7. For each unverified record, take the difference in the two review weights. Add negative differences to the lower bound and positive ones to the upper bound. Identical weights cancel. The bounds describe missing labels for these fixed decisions only. They do not measure future performance, revisions or sampling uncertainty.

These are exploratory comparisons. We had already studied the later years. The early check scored 2016–2018 using the 2020 archive. It contained no confirmed increases outside the original group, so it could not establish how well a fallback would work. We examined the pooled methods before adding services and the matched reserve tests. All nine methods at all nine combinations of budgets and rise thresholds appear in [reach.json](reach.json), including worse results. No method here should decide aid eligibility.

## How it works

For each year, start with the previous year's archive. Refits reproduce each indicator's reporting lag. The training rows have known hunger history and outcomes. Fallback models omit the hunger features and use that same training population. Places with missing data can have systematically different risks.

- **Budget.** Round 10%, 20% or 30% of the original eligible records up each year. Keep that number fixed across methods. A reserve is a fraction of the resulting slots, rounded down each year. Return unused slots to the main group. Share ties evenly.
- **Original and reserves.** Preserve the original blended ranking in the main group. The 10% and 20% reserves use the existing regression on seven [context signals](HUNGER.md). The next four methods use the same 20% reserve to isolate how the extra records are ranked.
- **Services.** Include the latest gaps and three-year changes in DPT vaccination, basic drinking water and electricity coverage, together with context and four-year price and growth averages. These are national indicators, with no individual health information. The model cannot infer disease or establish causality.
- **Pressure rule.** Combine the mean price and growth signals, the mean crop and production signals, two displacement signals and the income level. Missing terms contribute zero.
- **Regression and trees.** Add price and growth averages to the seven signals. Average the logistic and gradient-boosted tree scores for the tree variant. The trees use 80 iterations, five leaves, a minimum of 30 rows per leaf, learning rate 0.05 and L2 penalty 2.
- **Pooled variants.** Train separate models with and without hunger information. The full model also sees the latest hunger level, annual changes and their mean absolute transformed magnitude. Both groups compete for the same slots without a quota. Raw model scores need not be equally calibrated.

We used the [World Bank's forecast study](https://documents1.worldbank.org/curated/en/304451600783424495/pdf/Predicting-Food-Crises.pdf) and a [review of food insecurity forecasting](https://doi.org/10.1016/j.gfs.2025.100859) to inform the comparisons. Their acute food insecurity targets differ from our chronic undernourishment measure. See [WDI sources and attribution](REPLAY.md) and [model implementation](reach.py).

## Offline questions

A small logistic classifier learns eight English question topics from [handwritten examples](questions.py). It chooses an answer template from the [local code](questions.js). The selected report supplies every count. A low score prompts suggestions. The classifier can misunderstand a question, particularly one about several topics. It cannot answer general questions, make live forecasts or change the settings. The 40 example checks are regression tests used during development. They do not estimate real-world language accuracy.

## Reproduce

Python 3.12, NumPy 2.3.5 and scikit-learn 1.8.0 were used on CPU. The saved HTML needs only a browser. Run these commands from the repository root to rebuild it.

```sh
python3 -m pip install numpy==2.3.5 scikit-learn==1.8.0
python3 world/reach.py
python3 world/questions.py
python3 world/forecast.py --out world.html
python3 -m unittest discover -s world -v
node --test world/questions.test.cjs
```

The [2025 extension](reach_2025.json) fixes 34 reviews among 200 records, including 30 without recent histories. It checks the original 170 against the [previously published assignments](comparison_2025.json). Run `python3 world/next_release.py --reach` to reproduce the digests. Add `--live` to check the World Bank feed once or `--file response.json` to score a saved response. Scoring waits for at least 100 paired outcomes in the original group and at least one in the extra group. Sparse evidence will still be uncertain. The 16 December 2026 response had zero pairs. This is a delayed historical check, with no automatic polling.
