# How stable are AIdealAI’s hunger warnings?

[Run in Colab](https://colab.research.google.com/github/StepenkoAnatoli/AIdealAI/blob/main/world/HungerGPU.ipynb) · [Notebook for Kaggle](HungerGPU.ipynb) · [Full results](stability.json) · [Original experiment](HUNGER.md)

**Averaging 512 retrained models found 28 of 50 historical increases. The original model found 27.** With a different random seed the gain disappeared. We kept the original model as the default. Both approaches raised 90 confirmed false alarms in the main comparison. These warnings are for historical research only.

## Run the experiment

1. Open the notebook. In [Colab](https://research.google.com/colaboratory/faq.html) choose **Runtime → Change runtime type → GPU** if a free session is available. In [Kaggle](https://www.kaggle.com/docs/notebooks) import the notebook, enable Internet and select a GPU accelerator. Availability varies. A CPU is enough for this experiment.
2. Select **Run all**. The log identifies the device used for the batched fits. Choose `DEVICE = "gpu"` to stop if CUDA is unavailable. The default `auto` accepts CPU. No API keys, paid models or Drive access are needed.
3. Check the final table. The notebook verifies 32 files from a [fixed version](https://github.com/StepenkoAnatoli/AIdealAI/tree/7821cd20412cd1fc938b0ef10b371b5b3876ad66/world) before running the code. To run offline, set `ARCHIVE` to a local copy of [that ZIP](https://codeload.github.com/StepenkoAnatoli/AIdealAI/zip/7821cd20412cd1fc938b0ef10b371b5b3876ad66).

The notebook checks all nine aggregate results against the saved CPU report. By default NumPy independently checks 36 coefficient vectors. Set `VERIFY_ALL = True` for all 6,156. The published run used CPU with Python 3.12, PyTorch 2.16.0+cpu and NumPy 2.3.5. CUDA performance and hosted notebook execution remain unverified.

## What changes when training data change?

For each year from 2021 through 2024, use the previous year's archive. Sample as many economies as were present in the training rows, with replacement. Each sampled economy contributes its entire training history with its sampled multiplicity. Keep the prediction pool and fixed pressure rule unchanged. Refit the penalized regression and calculate the blended ranking for every draw. The ensemble averages these scores before selecting the same number of review slots. Ties share slots.

At a one-point rise and 20% review capacity, about 12 of 131 original flags changed per draw across four years. Of the 106 warnings repeated in at least 80% of draws, **22 were confirmed, 73 false alarms and 11 unknown**. Repetition measures sensitivity to training data. It cannot establish accuracy. The 80% cutoff is descriptive and does not change model decisions.

| Minimum rise in percentage points | Share reviewed | Original hits | Ensemble hits | Range across five seeds |
| ---: | ---: | ---: | ---: | ---: |
| 0.5 | 10% | 21 | 22 | 22 |
| 0.5 | 20% | 43 | 42 | 41–42 |
| 0.5 | 30% | 59 | 60 | 59–60 |
| 1 | 10% | 14 | 14 | 14 |
| 1 | 20% | 27 | 28 | 27–28 |
| 1 | 30% | 37 | 36 | 36 |
| 2 | 10% | 8 | 8 | 7–8 |
| 2 | 20% | 17 | 18 | 18 |
| 2 | 30% | 21 | 21 | 21 |

The main run uses seed 317. Seeds 318–321 test sensitivity to random draws on the same records. These ranges do not capture shared shocks, publication changes or uncertainty about future years. We have studied these years repeatedly. The default experiment had 13 unknown ensemble outcomes versus 14 for the original.

## How much do revisions matter?

We scored identical flags against two editions of the outcome data. For each year, take the first following archive with at least 100 economies reporting both values. Compare only records observed in that edition and in 2026. Compute each annual difference within one edition. For 2024, there is no distinct earlier edition with adequate coverage.

| Target | First archive | Paired records | Rises removed / added | Original hits, early → revised | Ensemble hits, early → revised |
| --- | --- | ---: | ---: | ---: | ---: |
| 2021 | 2023 | 146 | 10 / 5 | 11 → 5 | 12 → 6 |
| 2022 | 2024 | 153 | 7 / 7 | 10 → 7 | 10 → 7 |
| 2023 | 2025 | 149 | 6 / 4 | 5 → 7 | 5 → 7 |

In total, 39 of 448 paired records crossed the one-point threshold. The original found 26 of 45 rises in earlier releases and 19 of 38 after revisions. These totals cover a smaller pool than the four-year comparison above.

## A comparison fixed before the next data release

The [2025 record](comparison_2025.json) fixes four methods at 34 reviews among 170 eligible economies. Each digest binds the economy codes and review weights, including zeros. The original and ensemble chose identical records. This test can still compare them with the highest-burden and pressure rules. Only data from the 2024 archive enter the rankings, using the project's common roster. The 2025 calendar year has already passed. This is a delayed-outcome test.

The [World Bank response](https://api.worldbank.org/v2/country/all/indicator/SN.ITK.DEFC.ZS?date=2000:2025&format=json&per_page=20000) dated 16 December 2026 contained zero paired outcomes. The checker verifies all four digests before scoring. It returns **pending** below 100 eligible pairs, keeps missing outcomes separate and reports the release date and response checksum. Save the raw response to reproduce any future score. Compare different editions separately. No automated polling runs.

## Reproduce locally

Python 3.10+ with NumPy and PyTorch is sufficient for the new study. The dashboard and earlier studies still work without PyTorch.

```sh
python3 world/stability.py --device cpu --verify-all --out results.json
python3 world/next_release.py
python3 world/next_release.py --live
python3 -m unittest discover -s world -v
```

Use `--device gpu` on a CUDA host. Use `--seed 318` through `--seed 321` for the sensitivity runs. Use `--file response.json` instead of `--live` for a saved WDI response. To rebuild the published notebook and dashboard from the saved report, run `python3 world/gpu_notebook.py` and `python3 world/forecast.py --out world.html`.

## Research and data

The design draws on [bootstrap stability assessment](https://www.bmj.com/content/386/bmj-2023-078276), [Breiman's bagging method](https://doi.org/10.1007/BF00058655), [FAO's description of undernourishment revisions, Box 2.1](https://www.fao.org/fileadmin/templates/cfs/CFS53/Plenary_documents/Inf.15_SOFI_Report/EN_compiled.pdf#page=33) and [Hubverse guidance on versioned outcomes](https://docs.hubverse.io/en/latest/user-guide/target-data.html). These sources inform the methods and do not validate the model.

The [2024 panel](context/2024.csv) adds 32,069 rounded values from the [World Development Indicators archive](https://datatopics.worldbank.org/world-development-indicators/wdi-archives.html). See the [input definitions and attribution](HUNGER.md) and [source checksums](sources.json). Adapted from the World Bank, FAO, IMF, UNHCR and other contributors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [World Bank terms](https://data.worldbank.org/summary-terms-of-use). No endorsement is implied.
