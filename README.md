# AIdealAI

**Can we build a fairer world, and how would we know if we succeeded?**

AIdealAI combines a local AI assistant, a simulated civilization and a laboratory for testing ideas against public data. We want to explore how people with unequal starting opportunities can cooperate, prevent suffering and still have a say in decisions that affect them.

Our starting principles are compassion, equal human worth, freedom to disagree and accountability. We want the assistant to question our assumptions, including its creator’s. If a policy helps most people but harms a smaller community, we want that harm visible.

## Android app

[Download AIdealAI 1.0.1 for Android](https://github.com/StepenkoAnatoli/AIdealAI/raw/refs/heads/main/android/releases/AIdealAI-1.0.1.apk) · [Installation, checksum and source](android/README.md)

Open the APK and tap **Install**. Ask short questions about historical hunger warnings, explore 217 economies or simulate two villages in a drought. The app runs offline without a subscription, API key or desktop server. The open-ended Ollama chat remains a desktop feature.

## Explore world challenges

[Run the hunger model in Colab](https://colab.research.google.com/github/StepenkoAnatoli/AIdealAI/blob/main/world/HungerGPU.ipynb) · [Test results](world/STABILITY.md) · [Research guide](world/README.md) · [Download the offline dashboard](https://github.com/StepenkoAnatoli/AIdealAI/raw/refs/heads/main/world.html)

We study where food shortages, gaps in essential health services, drinking water and electricity access intersect. The dashboard compares historical forecasts with published outcomes and gives local teams questions to investigate. Download and open `world.html` on its own or use the world indicators link from the local app.

**Who gets missed?** Open **Review gaps** in the downloaded dashboard to compare nine approaches and ask short questions in English, even offline. In a historical test with 67 reviews, the services model found 17 of 64 rises in undernourishment. The original found 14. A simple rule also found 17. At 131 reviews the existing reserve strategy did better than the services model. [See the tradeoffs](world/REACH.md).

**How reliable are the warnings?** We retrained the hunger model 512 times per year and threshold. Averaging the rankings found 28 of 50 historical increases at the main setting. Changing the random seed reduced that to 27 in one run. We kept the original model as the default. Open **Would the same warnings come back?** on the dashboard to see how results change.

**Hunger warnings account for economic pressure, harvests and displacement.** In a historical test covering 2021–2024, the new model found 27 of 50 eligible increases in undernourishment. The previous model found 24 at the same review budget. A fixed rule also found 27, so a reliable advantage remains unproven. The blended model raised 90 false alarms and 14 flags with unknown outcomes.

The dashboard opens with the [food comparison](world/HUNGER.md). Try reserving some of the same 131 reviews for places with missing histories. The [earlier archive test](world/REPLAY.md) remains available for other indicators. These results are for research only.

The historical experiment and the two-village simulation are separate. The Ollama chat sees the simulated villages only. The offline dashboard answers questions from the selected historical comparison.

## Run the village model offline

Download [index.html](index.html) and open the saved file in a browser. The **Learned policy** section runs our own neural network, including its trained weights, directly on your device. It needs no installation or model download. Change the drought or transport slider to try a new forecast. **New world** changes starting conditions and future harvests. Read the highlighted row to compare predicted and actual missed meals for each village.

### How the model chooses

We trained a network on 1,800 simulated worlds. Its six inputs are the two loss rates plus each village’s mean initial stock and mean harvest chance. It sees no future harvests. Twenty-four hidden units feed 14 outputs, one prediction per village for each of seven rules.

The original rules cover local sharing, cross-village sharing and an export reserve of four. Pooling lets people share the last spare meal locally. Exporters can then keep zero, one or four extras each, or keep a shared buffer of 35 meals per exporting village until the last day. That size is an assumption we can test.

Standard cross-village sharing is the fallback. The model can switch to a pool with a reserve only if neither village is predicted to miss more meals. It minimizes the predicted total plus the higher village count. A warning appears if either village actually does worse. These checks cannot guarantee fairness for individuals.

### What changed after testing

On development seeds 20000–20399, the first revision increased hunger for at least one village in 34 of 400 worlds compared with standard sharing. Adding reserve requirements, separate constraints and a shared buffer reduced that count to 8 on the same worlds. We then tested the revised version on 500 new worlds (seeds 30000–30499).

| Rule | Valley mean | Hill mean | Total mean |
| --- | ---: | ---: | ---: |
| Standard cross-village sharing | 362.004 | 0.056 | 362.060 |
| Pool and export all surplus | 333.792 | 0.370 | 334.162 |
| Fixed shared buffer | 339.572 | 0 | 339.572 |
| Learned choice | 340.056 | 0 | 340.056 |

The model averaged 22.004 fewer misses than standard sharing (paired 95% bootstrap interval 20.192 to 23.830 fewer). One village did worse in 3 of 500 worlds. The fixed shared buffer beat the model by 0.484 meals on average (interval 0.098 to 0.942). The evidence favors keeping this simple rule as a benchmark. Exporting everything produced the lowest total at a cost to Hill.

The intervals resample paired worlds 2,000 times with one trained network. They do not cover retraining variability or real-world uncertainty. On the [original version’s](https://github.com/StepenkoAnatoli/AIdealAI/tree/831b0096544c3492851aba186d5911fc51b1a5a4) 400 comparison worlds the mean fell from 343.82 to 320.87. The new rules account for much of that gain.

### Research behind the second pass

- [Achiam et al.](https://proceedings.mlr.press/v70/achiam17a.html) motivated separating objectives from constraints. Our implementation filters predictions and uses supervised learning.
- [MIT inventory lectures](https://ocw.mit.edu/courses/esd-273j-logistics-and-supply-chain-management-fall-2009/34e5cfa83eac1bf9711374828c260a22_MITESD_273JF09_lec05.pdf) motivated testing a shared reserve.
- [Agarwal et al.](https://proceedings.neurips.cc/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html) motivated reporting uncertainty alongside averages.

## Talk to AIdealAI (optional)

Install [Node.js 22 or newer](https://nodejs.org/) and [Ollama](https://ollama.com/download) on a computer. Start Ollama, download or clone this repository and open a terminal in the project folder. Run these commands once to download the model and start the app.

```sh
ollama pull qwen2.5:1.5b
node server.cjs
```

Open [AIdealAI on this computer](http://127.0.0.1:8787). Scroll to **Ask AIdealAI**, type a question and press **Send**. On later visits, start Ollama and run `node server.cjs` again. Stop the server with Ctrl+C. Opening `index.html` directly runs only the simulation.

Try asking **“Which village benefited most? What would we need to measure before calling the outcome fair?”** Then raise the transport loss and compare again.

The default [Qwen2.5 1.5B](https://ollama.com/library/qwen2.5) model is a roughly 986 MB download. It runs locally with no paid API key. To try another installed local chat model, set the environment variable `AIDEAL_MODEL` to its Ollama name before starting the server.

## What is actually intelligent?

The trained predictor handles the policy choice. A separate existing language model generates conversational answers. AIdealAI supplies its guiding principles, the current experiment settings, each village’s results and up to three previous exchanges. Changing the simulated world, refreshing or clearing chat resets context. The app saves no chat database and does not train on your messages.

The model can make mistakes. Check its claims against the table. It cannot change the simulation, make decisions for real people or learn new weights during chat. We have not trained a foundation model.

## First experiment · Two villages, one drought

Two hundred simulated residents live through 60 days. Valley starts with less food and experiences a drought on days 21–40. We replay identical harvest draws under three rules. With default losses of 70% during drought and 10% in transit, these are the means across seeds 1–100.

| Sharing rule | Missed meals per world |
| --- | ---: |
| No sharing | 1,564.04 |
| Within each village | 968.66 |
| Within and then across villages | 152.23 |

One resident missing two meals counts twice. Sharing is automatic, donors keep one spare meal, and hunger has no effect on future work. The numbers depend on these invented rules. They say nothing directly about violence or the best form of government.

## Where we’re going

1. Give residents different needs, trust levels and the choice to cooperate or refuse.
2. Test the historical screen on new releases with local partners and measure false alarms and missed problems.
3. Track repeated hunger, unequal starting opportunities and costs to donors alongside total hunger.
4. Let the assistant propose rules in a sandbox. Compare them with simple baselines on unseen worlds and publish failures as well as successes.

## Check the work

```sh
node train.cjs
node test.cjs
node --test chat.test.cjs
```

The training command repeats the experiment and checks the embedded parameters (tested on Node 24.24.0, floating-point results can vary by runtime). Use `node train.cjs --write` to replace the embedded weights after changing the model. The second command checks 100 worlds and daily food accounting. The third exercises the page logic and HTTP server with a simulated Ollama endpoint. The chat test does not measure language model quality. To check real inference, run the app with Ollama and compare an answer with the displayed totals.
