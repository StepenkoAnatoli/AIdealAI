# World indicators · AIdealAI experiment 02

Can historical data help a small research team decide which changes deserve a closer look? This experiment compares annual patterns across food, health services, water and electricity. It does not diagnose illness, predict famine or determine eligibility for aid.

[Download the dashboard](https://github.com/StepenkoAnatoli/AIdealAI/raw/refs/heads/main/world.html) and open the saved file in a browser. Start with **[Hunger warnings](HUNGER.md)** for the latest comparison, or use the **[Archive test](REPLAY.md)** to explore all four indicators. The **Explore a place** and **Original test** tabs show the earlier single-release experiment described below. The place viewer compares 2023 forecasts to published values because 2023 is the last common year in this snapshot. The charts start in 2019. There is no live feed.

Open **[Review gaps](REACH.md)** to see which confirmed increases each method gained or lost. Try asking “How many did we miss in 2023?” in the offline dashboard. The question classifier runs in your browser.

[Run the hunger model on CPU or GPU](https://colab.research.google.com/github/StepenkoAnatoli/AIdealAI/blob/main/world/HungerGPU.ipynb) · [See what changed after retraining and data revisions](STABILITY.md). The new notebook verifies the archived inputs and checks its results against a CPU reference.

[Run the original single-release notebook in Colab](https://colab.research.google.com/github/StepenkoAnatoli/AIdealAI/blob/main/world/AIdealAI.ipynb). It includes the CSVs and visible Python training code. Run all cells on CPU or choose an available free GPU runtime. No external API keys or dataset downloads are required. Colab limits vary. The notebook always computes a CPU reference. On a CUDA runtime with compatible CuPy, it also fits on GPU and checks the result against CPU. A NumPy backend means CPU. A GPU is optional for this small dataset.

## What to test on the ground

These are examples of questions for local partners, independent of the models. Effects on real people require independent evaluation and community input.

| Connection | Check first | Possible comparison | Measure |
| --- | --- | --- | --- |
| Food and care | Do price rises and clinic travel costs coincide with skipped visits? | Where markets function, assess a voluntary cash support pilot alongside existing services. | Food affordability, forgone visits, exclusion and price changes |
| Electricity and clinics | Do power outages coincide with cancelled visits? | Evaluate backup power with a willing facility and track other changes in staffing. | Hours of service, cancellations and maintenance costs |
| Water and health | Is the constraint collection time, interruptions or contamination? | Compare service before and after repairs with similar sites, without delaying urgent repairs. | Collection time, outages and locally verified water quality |

Research background includes [WFP on cash transfers](https://www.wfp.org/cash-transfers), [WHO on electricity in health facilities](https://www.who.int/news-room/fact-sheets/detail/electricity-in-health-care-facilities) and [WHO drinking-water guidance](https://www.who.int/publications/i/item/9789240121225). None of these organizations has validated this tool.

## Original test with hindsight

This first experiment excluded cases whose outcomes would later go missing and used updated history unavailable at the time. The archive replay corrects the main review pool and training dates. The original counts below are for comparison only.

**What level might the next annual release show?** Use the four preceding annual observations of the target. Include previous values and changes in all four series, with missing auxiliary values masked. Training excludes cases with missing target history or missing outcomes. A fixed random layer with 64 tanh units and a robust ridge regression output learns the annual change. Compare with the prior value, continuation of the three-year average slope and continuation of the last annual change. Predictions are bounded from 0 to 100 with a lower reporting bound of 2.5 for food.

Fit through 2016, select the lowest mean absolute error in 2017–2020, then refit through 2020. Hold training fixed for one-year tests from 2021 onward, using observed lagged values as they become part of each historical window. There are 2,911 eligible economy–year–indicator records. This is a time split, so economies recur. Every eligible record has equal weight. The health index ends in 2023 and other series in 2024.

| Test mean absolute error | No change | Three-year trend | Last change | Learned | Selected on validation |
| --- | ---: | ---: | ---: | ---: | --- |
| Undernourishment | 0.509 | 0.514 | 0.384 | 0.343 | Last change |
| Health service coverage | 0.852 | 1.050 | 1.335 | 0.921 | No change |
| Basic water | 0.314 | 0.064 | 0.040 | 0.047 | Last change |
| Electricity | 0.812 | 0.662 | 0.820 | 0.672 | Learned |

Errors are percentage points except for health index points. Choosing a model on validation does not guarantee that it wins later. The learned level model missed all 112 one-point drops in the health index. A low mean error can hide missed declines.

**Where would limited review time catch deterioration?** After seeing those errors we added a separate regularized logistic classifier trained through 2020. It flags the highest-scoring fifth of eligible records per year, rounded up. Deterioration means at least a one-point increase in undernourishment or decrease in coverage. This convention is arbitrary and has different implications for each indicator. Flags are aggregated for evaluation. No country priority lists are published.

| Indicator | Reviewed | Caught / total | Missed | False alarms | Expected catches from prior trend | Expected at random |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Food | 133 | 56 / 64 | 8 | 77 | 54.1 | 12.9 |
| Health | 117 | 36 / 112 | 76 | 81 | 20.4 | 22.6 |
| Water | 164 | 1 / 1 | 0 | 163 | 1.0 | 0.2 |
| Electricity | 172 | 11 / 33 | 22 | 161 | 4.8 | 6.6 |

The trend comparison uses an equal review budget and averages ties. The classifier breaks exact ties in dataset order. Food detection is close to the trend rule and health misses most drops. A single water event is insufficient for evaluation. The classifier reuses the period that inspired it, so its results are exploratory. The [archive replay](REPLAY.md) evaluates publication delays and missing outcomes. An independent future trial remains necessary.

## Data and limitations

Adapted from [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators), World Bank, API release dated 2026-12-16, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [World Bank data terms](https://data.worldbank.org/summary-terms-of-use). The archive keeps 19,181 nonmissing values for 2000–2024 across a roster of 217 economies. We removed regional aggregates, pivoted to annual columns and rounded to three decimal places. Blanks mean missing. The dashboard rounds for display.

- [FAO undernourishment](https://data.worldbank.org/indicator/SN.ITK.DEFC.ZS) measures sustained dietary energy shortfalls. A value of 2.5% may indicate a value below 2.5%.
- [WHO service coverage index](https://data.worldbank.org/indicator/SH_UHC_SCI) is a composite index. It cannot identify sick people or measure financial hardship.
- [WHO/UNICEF JMP basic drinking water](https://data.worldbank.org/indicator/SH.H2O.BASW.ZS) does not establish local water safety.
- [World Bank electricity access](https://data.worldbank.org/indicator/EG.ELC.ACCS.ZS) does not measure clinic reliability.

Revisions, smoothing, interpolated estimates and publication delays may make retrospective performance optimistic. The data reflect one release, not the information actually available at each historical date. National averages conceal local differences. Overlapping changes do not establish a cause. The dashboard's questions are written examples, not learned treatment recommendations.

## Reproduce locally

From the repository root, use Python 3.10+. The saved reports were made with NumPy 2.3.5 and scikit-learn 1.8.0 ([REACH.md](REACH.md)); NumPy 1.24+ also runs everything, but then the exact refit test skips.

```sh
python3 -m pip install numpy==2.3.5 scikit-learn==1.8.0   # the versions the saved reports used (REACH.md)
python3 world/forecast.py --out world.html
python3 -m unittest discover -s world -v
python3 world/notebook.py
```

For a configured CUDA environment with [CuPy](https://docs.cupy.dev/en/stable/install.html), use `python3 world/forecast.py --device gpu`. The command fails if the requested GPU is unavailable. The notebook can fall back to CPU. The CPU run was tested on Python 3.12 and NumPy 2.3.5. GPU operation remains unverified.

To inspect a new WDI release without changing this snapshot, run `python3 world/snapshot.py new-data`. The destination must be new. This downloads the same 2000–2024 window for revision comparisons. Adding later observation years requires revising the date range, splits, tests and displayed periods.
