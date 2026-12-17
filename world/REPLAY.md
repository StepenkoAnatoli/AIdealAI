# How well did early warnings survive a realistic delay?

**The model did not reliably beat a simple rule.** With capacity to review about a fifth of each year's records, AIdealAI caught 58 of 121 eligible rises in undernourishment. Prioritizing the places with the highest last reported undernourishment caught 63. An analysis with hindsight made detection look much better.

[Download the dashboard](https://github.com/StepenkoAnatoli/AIdealAI/raw/refs/heads/main/world.html) and open it locally. Choose **Archive test** for the original four indicators. The newer **[Hunger warnings](HUNGER.md)** tab compares additional economic signals. The **Archive test** lets you vary the indicator, review capacity and threshold. The published results contain no AI-generated priority list. These annual, country-level estimates cannot classify a crisis, identify a sick person or decide who receives aid.

## What we tested

For each target year we use the previous year's last archived World Development Indicators workbook. A case is an economy and year. A deterioration means a rise of at least one percentage point in undernourishment, or a drop of at least one point in coverage. This is a research convention with no clinical or operational meaning. The comparison uses the 2026 release to score past changes, so the outcomes are revised estimates.

| Indicator and target years | Records eligible | Flagged | Caught / known events | Missed | False alarms | Unknown flags | Further events outside pool |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Undernourishment 2016–24 | 1,375 | 278 | 58 / 121 | 63 | 202 | 18 | 23 |
| DPT immunization 2016–24 | 1,721 | 349 | 135 / 626 | 491 | 214 | 0 | 3 |
| Basic water 2018–24 | 1,430 | 289 | 2 / 2 | 0 | 269 | 18 | 0 |
| Electricity 2018–24 | 1,505 | 302 | 25 / 65 | 40 | 277 | 0 | 0 |

Food precision was 58 / 260 (22.3%) among flags with known outcomes. Recall was 58 / 121 (47.9%) among eligible cases with known deteriorations. Another 23 deteriorations occurred where the model lacked the required history. Including these lowers reach to 58 / 144 (40.3%). Two water events are insufficient to assess reliability.

### Equal review budgets

| Indicator | Model | Worst recent change | Highest burden | Single indicator model | Held-out economies | Random |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Food | 58 | 51.3 | 63 | 61 | 55 | 24.4 |
| DPT | 135 | 142.8 | 130.9 | 139.5 | 133 | 127.0 |
| Water | 2 | 0 | 2 | 2 | 2 | 0.4 |
| Electricity | 25 | 10.1 | 28 | 25 | 26 | 13.0 |

Counts are expected catches, averaging ties at the cutoff. Higher burden means higher undernourishment or lower coverage. Held-out scores come from five deterministic folds in which each economy's entire history is excluded when fitting its model. These folds test transfer within this dataset. They do not establish performance in new regions or shocks.

For food the paired difference versus highest burden was −5 detections. A descriptive 95% interval ranged from −23 to +14. We resampled 217 economy-level contributions 2,000 times, keeping their years together and the original selections fixed. This checks sensitivity to which economies contributed detections. It excludes refitting, revised budgets, common year shocks and selection across many settings. It cannot prove that either method is better.

### How much does hindsight matter?

We intersected the eligible sets and required known outcomes **only for this diagnostic**. We re-ranked that common set at the same 20% budget. Results count detections.

| Inputs available to training and ranking | Food / 121 | DPT / 626 | Water / 2 | Power / 65 |
| --- | ---: | ---: | ---: | ---: |
| Previous year's archive | 58 | 135 | 2 | 25 |
| Substitute revised values only in originally observed cells | 69 | 124 | 2 | 28 |
| Revised history through the year before the target | 101 | 134 | 2 | 38 |

Only the first row uses contemporaneous inputs. Row two retains any observation later withdrawn. Row three also changes coverage, how recent the data are and which training windows exist. This comparison cannot isolate a causal effect. The direction depends on the series.

Even outcomes change. In the first later archived year-end release covering both dates for at least 100 economies, 115 of 1,116 comparable food records had a different one-point event classification from the 2026 release. The same comparison changed 153 of 1,720 DPT labels, 0 of 1,365 water labels and 19 of 1,284 electricity labels. Cases without a sufficiently broad earlier release through 2025 are excluded from this comparison.

## Design and checks

1. Keep a common roster of 217 economy codes. Workbooks from 2015–2023 supply inputs. The 2024–2025 workbooks extend the revision check. Use the December 2026 snapshot for outcome scoring. Each year's training and ranking use only that historical workbook and observations dated before the target. For example, the December 2020 food history ends in 2018.
2. For each series, use the last year with at least 100 values. Require four consecutive observations of the target series ending then. Skip years with fewer than 50 eligible economies or 100 training examples. Earlier annual water and electricity data lacked sufficient history. For each historical training target, shift all four input windows back together, preserving each indicator's delay. Mask missing auxiliary data. Require a known annual change for training. Never use future outcome availability to select the main review pool.
3. Fit a new ridge-penalized logistic regression per archive and target. Inputs are scaled levels, three transformed annual changes per series and missingness indicators. If a training set contains a single class, give it a constant score. Use the top fraction by score within each target year, rounded up. Compare three review budgets (10%, 20%, 30%) and thresholds of 0.5, 1 and 2 percentage points. DPT values are whole percentages here, so 0.5 and 1 can yield the same labels. Full results are in [audit.json](audit.json).
4. Measure false alarms, misses, unverified flags and excluded events separately. One record is one vote regardless of population size. This is exploratory historical evaluation, not independent prospective validation. The earlier single-release test also changed the target set, model inputs and years. Do not directly compare its 56 / 64 food figure to this replay.
5. Refit with scikit-learn's independent solver, check extracted cells against original worksheets, perturb future values, remove later releases and test ties and missing outcomes. Reproducible unit tests exercise each historical ranking and all 36 scenarios.

## Research and next experiment

- [FAO](https://www.fao.org/measuring-hunger/access-to-dietary-energy/about-the-prevalence-of-undernourishment-%28pou%29/) describes chronic undernourishment. [IPC](https://www.ipcinfo.org/ipcinfo-website/ipc-overview-and-classification-system/ipc-acute-food-insecurity-classification/en/) classifies acute food insecurity using a broader process. Our annual change is a different question.
- [FEWS NET](https://fews.net/about/projections) and the [World Bank Joint Monitoring Report](https://www.worldbank.org/en/brief/2025/11/13/joint-monitoring-report) motivate checking multiple local signals. The next food test should add dated market prices and rainfall data, freeze rules before opening a new period and measure whether warnings arrive in time to help. Keep the simple burden rule as a comparator.
- [WHO/UNICEF DPT coverage](https://data.worldbank.org/indicator/SH.IMM.IDPT) measures vaccination coverage among children aged 12–23 months. It replaces the broader health index only in the replay because older service index releases lacked consecutive annual observations. A decline is not a disease outbreak. [WHO water methods](https://www.who.int/data/gho/indicator-metadata-registry/imr-details/4818) explain why smooth estimated trends can occur even with limited field observations.
- [Saito and Rehmsmeier](https://doi.org/10.1371/journal.pone.0118432) motivate reporting precision and recall on rare events. [Time series cross-validation](https://otexts.com/fpp3/tscv.html) and [grouped folds](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html) informed the chronological and economy holdouts.

## Reproduce on CPU

Python 3.10+ and NumPy 1.24+ are sufficient. No network, paid API or GPU is needed for these commands.

```sh
python3 world/replay.py
python3 world/forecast.py --out world.html
python3 -m unittest discover -s world -v
```

Optional solver comparison, tested with scikit-learn 1.8.0, runs with `python3 world/crosscheck.py`. The original Colab notebook covers the separate single-release exercise.

### Data provenance

Adapted from the World Bank's [WDI archives](https://datatopics.worldbank.org/world-development-indicators/wdi-archives.html) and API, FAO, WHO/UNICEF, WHO/UNICEF JMP and World Bank. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [World Bank terms](https://data.worldbank.org/summary-terms-of-use) apply. No endorsement is implied. The archive is December each year except November 2018. [sources.json](sources.json) lists URLs, worksheet numbers and SHA-256 digests of the original ZIP files. [releases](releases) contains selected, transposed and compressed CSVs for 2000–2024 rounded to three decimal places. Blanks mean unavailable. The 2026 supplement contains DPT only. Other outcomes come from [data](data). Reporting floors, national averages, definition changes and missing places limit comparability.

For optional re-extraction, place the exact ZIP archives in a folder and the dated DPT API response there as `SH.IMM.IDPT.data`. The live API can change. Create an empty output folder, then run `python3 world/extract.py INPUT_DIRECTORY OUTPUT_DIRECTORY`. The repository already contains the extracted tables, so re-extraction is unnecessary for the tests.
