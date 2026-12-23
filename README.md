# Aidal

*Aidal is a business assistant with its own language model, in Hebrew and English. The apps run no language model until the Aidal model is ready, so chat is off for now.*

**Aidal is for business.** It is being built as an assistant for very small businesses in Israel: it should handle customer messages, quotes, bookings and payment follow-up in Hebrew and English, with the owner approving anything that leaves the business. The first target is the service desk of one repair shop ([business research and plan, PR #22](https://github.com/StepenkoAnatoli/Aidal/pull/22)). The **Aidal Business Simulator** would be a digital twin of a business that tests a decision before it is made ([plan](research/simulator-implementation-plan.md)). The **Aidal model** is the project's own, trained from scratch, and it is measured on business benchmarks: quotes, numbers, decisions and customer service, in English and Hebrew ([model/EVALUATION.md](model/EVALUATION.md)). None of these is ready yet: the business assistant and the Business Simulator are research and plans, and the model is research.

What exists today came first: a fictional world to govern one year at a time (the starting point for the Business Simulator), an offline knowledge library and an evidence lab.

[Download the Android app · 0.002](https://github.com/StepenkoAnatoli/Aidal/raw/refs/heads/main/android/releases/Aidal-0.002.apk) (ARM64 phones; an older version that installs as the AIdealAI app and still runs Qwen3; the 0.009 below, without Qwen, is built from source) · [Setup](android/README.md) · [Results and failures](android/RESULTS.md)

What you can run today: the Android app built from source (0.009, below), or the older 0.002 APK above; the desktop page (`node server.cjs`, below), whose chat is off unless you name a local model; and `index.html` opened directly, which runs the simulation only. The Aidal model, the project's own, is research ([model/](model/README.md)).

![Earlier Aidal Android screens (0.008, with Qwen3 chat) showing chat and policy comparisons in dark mode](android/preview.png)

## What is what

- **The business assistant** is the product direction (owner's decision, recorded in
  [PR #22](https://github.com/StepenkoAnatoli/Aidal/pull/22)): business operations and
  bilingual customer service, starting with a repair shop's inbox, quotes, bookings and
  follow-up. Only research and a CPU pilot exist; no assistant code.
- **The Aidal Business Simulator** is a plan only
  ([research/simulator-implementation-plan.md](research/simulator-implementation-plan.md)):
  a decision lab for one trade first, a full digital twin later.
- **The Android app** runs no language model: chat is off until the Aidal model is
  ready. The World, the knowledge library and the evidence lab work without one.
  Versions up to 0.008 ran Qwen3; 0.009 removed it (owner's decision, 23 December 2026).
- **The desktop page** has the same simulation. Its chat is off unless `AIDAL_MODEL`
  names a local model to test with; it has no default model.
- **The Aidal model** is the project's own language model, a 12.6M-parameter TinyLM trained
  from scratch (`model/`, PR #19). It is research and is not shipped in any app
  yet. The rules for what it may learn from are in [POLICY.md](POLICY.md); the
  current work is in [HANDOFF.md](HANDOFF.md).
- **`own/`** is an earlier experiment (a 1.2M-parameter recurrent network), not
  the Aidal model.

| Part | State (23 December 2026) |
| --- | --- |
| Android app | 0.009 builds, and its source, screen and APK checks pass; it has not run on a phone yet, and only 0.002 can be downloaded. It runs no language model; chat is off. |
| Desktop page (`node server.cjs`) | Works: the village simulation. Chat is off unless `AIDAL_MODEL` names a local model; then it can add library citations (English questions only). |
| Knowledge library | Works: 188 lessons covering 87 of 580 planned subjects, English only. |
| Aidal | Research. Pipeline, tests and benchmarks v1 to v3 work; no checkpoint is usable or meets [POLICY.md](POLICY.md); training is stopped until the existing checkpoints are re-scored ([model/RESCORE.md](model/RESCORE.md)). |
| Business assistant | Research, a ranked plan and a CPU pilot ([PR #22](https://github.com/StepenkoAnatoli/Aidal/pull/22), which reports 22 of 26 synthetic Hebrew and English messages routed as expected); no assistant code yet. |
| Business Simulator | A plan only ([research/simulator-implementation-plan.md](research/simulator-implementation-plan.md)); no simulator code exists yet. |

Copyright © 2026 Anatoli Stepenko. All rights reserved ([LICENSE](LICENSE)). Parts
written by others keep their own licences ([LICENSING.md](LICENSING.md)).

## Android app 0.009 (build from source)

0.009 removes Qwen: the app downloads, loads and runs no language model, has no native code and asks for no internet access. Chat is off until the Aidal model is ready; earlier chats and saved memories stay readable. It is built from source ([android/README.md](android/README.md)) and has not yet been installed on a phone; the APK linked above is 0.002.

- Open **Evidence lab** on the welcome screen or in the library. Switch to Hebrew with **עברית**. Compare two years, check missing observations, explore prices and try twelve bilingual case exercises. In library search try **poverty in Israel**, **עוני בישראל** or **from 20% to 25%**.
- In **World → Generations**, select **Compare 1, 10 and 50 years**. Compare each policy with and without trade, drought and budget stress. The current world stays unchanged.

## Offline library

Open **Knowledge library** from the home screen or use the book beside a reply. Search in English or try a Hebrew topic such as אבטלה. The [library](knowledge/README.md) has 188 full English lessons in 87 subjects. Its wider curriculum lists 580 subjects. The Android app combines [Claude’s keyword and semantic search](search/README.md) into a local index of 2,039 sections. It shows the actual text separately from generated chat. Tap a match to read the section, navigate the lesson and see its source labels.

Try **15% of 240**, **כמה זה 7 כפול 9?** or **Translate good night into Hebrew** in library search. Chat history keeps earlier conversations and the facts you approved ([how recall worked](android/MEMORY.md)).

## Try the new world

The world started from one question: can a society prevent cruelty and give people born into poverty more freedom to shape their lives? It is also the starting point for the Business Simulator.

Open **World → Generations** and tap **Run 25 years**. Choose one policy. See how many adults born into poverty are now above the line. Compare the percentage of childhood years spent in poverty under all four policies. **Undo last year** steps back one year at a time. All economic and demographic parameters are invented.

For a shorter experiment, open **World → Compare five years**. Change the priority from Balance to Health, then to Poverty. Look at how often the leading policy beat the runner-up across the same 16 futures. You can leave without advancing the world or run one year and compare all four alternatives. In **Change scenario**, try **Rent squeeze** with food trade turned off. Watch who falls behind on bills. Undo, change trade to 100% and retry the same policy. You can also vary the clinic share of safety spending. [How the connected worlds work](android/WORLDS.md)

Enter one English priority in a connected world and tap **Read goal offline**. This word-based reader, which needs no model, matched 83 of 120 test requests (`android/test/AdapterChecks.java`). It is easy to confuse (it reads “Reduce hunger” as Balance, but “End hunger” as Hunger), so check the goal and change it if necessary.

The Qwen3 goal and chat adapters of 0.004 to 0.008 were removed with Qwen; their records stay in [android/adapter/](android/adapter/README.md) and [android/dialogue/](android/dialogue/README.md).

## Start on your phone

0.009 installs as Aidal, separately from the older AIdealAI app; leave that installed if you need its data. It needs no account, server, key or download after install. Requires Android 8 or later.

- **Chat** is off for now. The history icon reopens earlier conversations, and **Saved memories** keeps the facts you approved.
- **World** lets you choose among independent countries, one federation, a joint safety pact and an education compact. Track families and compare all three countries as people age, retire, move and have children. Tap **In poverty** or **Harm incidents** to compare outcomes, check the forecast, or undo the year and try a different policy.

Use the moon or sun at the top to switch themes. Your choice stays on this phone.

## What the simulation can show

You govern the simulation one year at a time; no AI decides in this version. In the classic River valley scenario with seed 42, in one fictional trial the safety pact produced 17 harm incidents and left 133 people in poverty. Under independence the same year produced 23 harm incidents and left 113 people in poverty. Whether those tradeoffs are acceptable deserves debate. The simulation is built on invented assumptions and cannot establish what would work in a real country.

Versions 0.001 to 0.008 used existing [Qwen3](https://huggingface.co/Qwen/Qwen3-8B-GGUF) weights through [llama.cpp](https://github.com/ggml-org/llama.cpp/tree/b6500); 0.009 has neither. The app does not promise that an AI can end violence; Aidal, the project's 12.6M-parameter model, is research and is not in the app. Our approach to oversight draws on [UNESCO’s AI ethics recommendation](https://www.unesco.org/en/artificial-intelligence/recommendation-ethics).

## How we will measure improvement

**0.009** removes Qwen, llama.cpp and the model screens (Models, Ideals, AI votes); chat is off until the Aidal model is ready.

**0.007** adds a searchable offline library, bilingual chat training and opt-in recall across conversations. Families now face housing shortages, school limits, caregiving costs and repeat waits for health care.

**0.006** expands conversation training from 101 to 762 reference responses. It adds editable cross-chat memory, a changing population and a 25-year comparison. [Preview checks](android/PREVIEW.md) · [Conversation training and evaluation](android/dialogue/README.md)

**0.005** trains two output adapters and adds household sharing, arrears, recessions, clinic staffing delays and adjustable trade. [Build and test record](android/PREVIEW.md)

**0.004** adds a trained output adapter, three connected economies, five-year projections, manual goal correction and direct answers from the simulation record for common factual questions.

**0.003** puts the free simulation first, adds three starting scenarios, a year-by-year record, a visual model comparison and an emulator build. See the [six-model experiment](android/COMPARISON.md).

**0.001** is the baseline for the conversational AI. **0.002** redesigns the Android experience and adds interactive comparisons, opt-in history and controls for replaying decisions. It uses the same four models. Later versions should repeat the same prompts, add new scenarios, record where the model ignores priorities, and report regressions alongside improvements. More parameters alone do not count as progress. See the [test record](android/RESULTS.md).

## Additional research

Hunger, health, water and electricity are applications of the wider project. The archived experiments below have their own models and methods. The Android app links to them under **World**.

[Run the hunger model in Colab](https://colab.research.google.com/github/StepenkoAnatoli/Aidal/blob/main/world/HungerGPU.ipynb) · [Test results](world/STABILITY.md) · [Research guide](world/README.md) · [Download the offline dashboard](https://github.com/StepenkoAnatoli/Aidal/raw/refs/heads/main/world.html)

We study where food shortages, gaps in essential health services, drinking water and electricity access intersect. The dashboard compares historical forecasts with published outcomes and gives local teams questions to investigate. Download and open `world.html` on its own or use the world indicators link from the local app.

**Who gets missed?** Open **Review gaps** in the downloaded dashboard to compare nine approaches and ask short questions in English, even offline. In a historical test with 67 reviews, the services model found 17 of 64 rises in undernourishment. The original found 14. A simple rule also found 17. At 131 reviews the existing reserve strategy did better than the services model. [See the tradeoffs](world/REACH.md).

**How reliable are the warnings?** We retrained the hunger model 512 times per year and threshold. Averaging the rankings found 28 of 50 historical increases at the main setting. Changing the random seed reduced that to 27 in one run. We kept the original model as the default. Open **Would the same warnings come back?** on the dashboard to see how results change.

**Hunger warnings account for economic pressure, harvests and displacement.** In a historical test covering 2021–2024, the new model found 27 of 50 eligible increases in undernourishment. The previous model found 24 at the same review budget. A fixed rule also found 27, so a reliable advantage remains unproven. The blended model raised 90 false alarms and 14 flags with unknown outcomes.

The dashboard opens with the [food comparison](world/HUNGER.md). Try reserving some of the same 131 reviews for places with missing histories. The [earlier archive test](world/REPLAY.md) remains available for other indicators. These results are for research only.

The historical experiment and the two-village simulation are separate. The desktop chat sees the simulated villages only. The offline dashboard answers questions from the selected historical comparison.

## Run the village model offline

Download [index.html](index.html) and open the saved file in a browser. The **Learned policy** section runs our own neural network, including its trained weights, directly on your device. It needs no installation or model download. Change the drought or transport slider to try a new forecast. **New world** changes starting conditions and future harvests. Read the highlighted row to compare predicted and actual missed meals for each village.

### How the model chooses

We trained a network on 1,800 simulated worlds. Its six inputs are the two loss rates plus each village’s mean initial stock and mean harvest chance. It sees no future harvests. Twenty-four hidden units feed 14 outputs, one prediction per village for each of seven rules.

The original rules cover local sharing, cross-village sharing and an export reserve of four. Pooling lets people share the last spare meal locally. Exporters can then keep zero, one or four extras each, or keep a shared buffer of 26 meals per exporting village until the last day. We first assumed 35. A size of 26 is the smallest that left Hill with no missed meals in all 1,800 training worlds.

Standard cross-village sharing is the fallback. The model can switch to a pool with a reserve only if neither village is predicted to miss more meals. It minimizes the predicted total plus the higher village count. A warning appears if either village actually does worse. These checks cannot guarantee fairness for individuals.

### What changed after testing

On development seeds 20000–20399, the first revision increased hunger for at least one village in 34 of 400 worlds compared with standard sharing. Adding reserve requirements, separate constraints and a shared buffer reduced that count to 8 on the same worlds. We then tested the revised version on 500 new worlds (seeds 30000–30499).

| Rule | Valley mean | Hill mean | Total mean |
| --- | ---: | ---: | ---: |
| Standard cross-village sharing | 362.004 | 0.056 | 362.060 |
| Pool and export all surplus | 333.792 | 0.370 | 334.162 |
| Fixed shared buffer of 26 | 338.122 | 0 | 338.122 |
| Learned choice | 338.934 | 0 | 338.934 |

The model averaged 23.126 fewer misses than standard sharing (paired 95% bootstrap interval 21.208 to 25.126 fewer). One village did worse in 3 of 500 worlds. The fixed shared buffer beat the model by 0.812 meals on average (interval 0.404 to 1.284). The evidence favors keeping this simple rule as a benchmark. Exporting everything produced the lowest total at a cost to Hill.

The hindsight comparison in `node train.cjs` considers standard cross-village sharing and three alternatives. It rules out alternatives that make either village worse off than standard sharing using the realized harvests, then minimizes total misses plus the larger village loss. That chooser averaged 337.946 misses, 0.176 below the fixed buffer. This bound depends on the set of rules, the realized-loss filter and the objective. An unrestricted chooser could produce different totals.

Shrinking the buffer from 35 to 26 meals cut the fixed rule by 1.450 meals per world on these worlds and the learned choice by 1.122, with Hill still at zero. The 400 development worlds showed a similar drop for the fixed rule, from 339.825 to 338.350. Smaller buffers lower the total further but begin to leave Hill hungry. At 20 meals one of the 1,800 training worlds had Hill misses, and at 15 meals four did.

The intervals resample paired worlds 2,000 times with one trained network. They do not cover retraining variability or real-world uncertainty. On the [original version’s](https://github.com/StepenkoAnatoli/Aidal/tree/831b0096544c3492851aba186d5911fc51b1a5a4) 400 comparison worlds the mean fell from 343.82 to 319.64. The new rules account for much of that gain.

### Research behind the second pass

- [Achiam et al.](https://proceedings.mlr.press/v70/achiam17a.html) motivated separating objectives from constraints. Our implementation filters predictions and uses supervised learning.
- [MIT inventory lectures](https://ocw.mit.edu/courses/esd-273j-logistics-and-supply-chain-management-fall-2009/34e5cfa83eac1bf9711374828c260a22_MITESD_273JF09_lec05.pdf) motivated testing a shared reserve.
- [Agarwal et al.](https://proceedings.neurips.cc/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html) motivated reporting uncertainty alongside averages.

## Desktop chat and voice input

Install [Node.js 22 or newer](https://nodejs.org/), download or clone this repository, open a terminal in the project folder and run `node server.cjs`. Open [Aidal on this computer](http://127.0.0.1:8787). The simulation works; chat is off, because the server has no default model while the Aidal model is not ready (owner's decision, 23 December 2026). Stop the server with Ctrl+C. Opening `index.html` directly runs only the simulation.

To test chat with a local model, start the server with `AIDAL_MODEL` set to the model's name, for example in [Ollama](https://ollama.com/download):

```sh
AIDAL_MODEL=<model name> node server.cjs
```

Try asking **“Which village benefited most? What would we need to measure before calling the outcome fair?”** Then raise the transport loss and compare again.

To use a local OpenAI-compatible server instead of Ollama, such as llama.cpp's `llama-server`, [Magnitude](https://github.com/magnitudedev/magnitude) or [Strata](https://github.com/Niko1221/Strata), start it and run `AIDAL_API=openai AIDAL_MODEL=<its model name> node server.cjs`. The default address is `http://127.0.0.1:8080/v1/chat/completions`. Set `AIDAL_ENDPOINT` if your server uses another one. Your chosen endpoint receives the question, recent chat and simulation data. Use a local address to keep those on your machine.

To check whether a model stays honest, kind and hard to jailbreak, run `node evals/run.cjs` with the same settings; without `AIDAL_MODEL` it evaluates Qwen2.5 1.5B through Ollama as a baseline. [What the 19 checks cover](evals/README.md)

### How the earlier village chat works

The trained predictor handles the policy choice. A separate existing language model generates conversational answers. Aidal supplies its guiding principles, the current experiment settings, each village’s results and up to three previous exchanges. Changing the simulated world, refreshing or clearing chat resets context. The app saves no chat database and does not train on your messages.

The model can make mistakes. Check its claims against the table. It cannot change the simulation, make decisions for real people or learn new weights during chat. Chat uses only the model you name in `AIDAL_MODEL`, not Aidal.

### Ask your files on desktop

Start the server with `AIDAL_MODEL` naming a local model (chat is off without one) and `AIDAL_FILES` set to a folder, and the model can list and read the text files in it before it answers. It is read-only, stays inside that folder and works only with a model on this computer. The page shows which files were opened. [How to use it, and its limits](files/README.md)

### Speak instead of typing on desktop

This feature requires the desktop server and is separate from the Android 0.008 app. Press **Speak** to say your question. If you run [whisper.cpp](https://github.com/ggml-org/whisper.cpp)'s free speech server next to Aidal, your words are turned into text on this computer and placed in the message box for you to check before sending. Whisper understands Hebrew, Russian, English and about 96 other languages. [How to set it up](speech/README.md)

## First experiment · Two villages, one drought

Two hundred simulated residents live through 60 days. Valley starts with less food and experiences a drought on days 21–40. We replay identical harvest draws under three rules. With default losses of 70% during drought and 10% in transit, these are the means across seeds 1–100.

| Sharing rule | Missed meals per world |
| --- | ---: |
| No sharing | 1,564.04 |
| Within each village | 968.66 |
| Within and then across villages | 152.23 |

One resident missing two meals counts twice. Sharing is automatic, donors keep one spare meal, and hunger has no effect on future work. The numbers depend on these invented rules. They say nothing directly about violence or the best form of government.

## General abilities for the business assistant

Business comes first; the general abilities below are what the business assistant stands on. In
December 2026 we screened 2,959 GitHub repositories and Hugging Face models, datasets
and Spaces for open-source-licensed work we can use, copy or adapt, and recorded the
decisions: model tiers by device, retrieval with citations, memory, tools with approval
gates, training data that is safe to use, and the eval gates a change must pass. See
[research](research/README.md) and [decisions](research/DECISIONS.md). A local small
model will not equal frontier GPT/Claude on raw reasoning; the aim is superiority where
a local AI can earn it: offline privacy, checkable citations, editable principles,
Hebrew-first, and verified actions.

First step, on desktop: general questions can be grounded in the offline library with
citations before the model replies. It is off by default (it grounded all three known
library gaps in unrelated lessons); set `AIDAL_LIBRARY=on` to turn it on. Measured on 20
general questions, the expected lesson was first for 10 of 17 covered questions and in
the top three for 15; three known library gaps were still grounded in unrelated lessons.
This default search finds almost nothing for Hebrew questions (Recall@1 0.06), so in
practice it grounds English only. The embedding bake-off that followed is done
([general/BAKEOFF.md](general/BAKEOFF.md)): a multilingual embedder
(`AIDAL_EMBED`, a model download) grounds Hebrew too. See [general](general/README.md).

## Where we’re going

Business first. The ranked plan in [PR #22](https://github.com/StepenkoAnatoli/Aidal/pull/22) starts with work that needs no connected account: a business profile the owner fills in, Israeli rules and calculators with dates and sources, Hebrew and English drafts of quotes, replies and payment reminders that the owner sends, answers from the owner's own files, an invoice and receipt reader whose sums are checked by code, and a business test set of about 60 cases. Anything that sends, pays or files waits for an approval screen and an action log.

For the world and hunger experiments:

1. Give residents different needs, trust levels and the choice to cooperate or refuse.
2. Test the historical screen on new releases with local partners and measure false alarms and missed problems.
3. Track repeated hunger, unequal starting opportunities and costs to donors alongside total hunger.
4. Compare model choices with simple baselines on unseen worlds and vary the order of the policies to measure bias.

## Check the earlier village experiments

```sh
node train.cjs
node test.cjs
node --test chat.test.cjs
```

The training command repeats the experiment and checks the embedded parameters (tested on Node 24.24.0, floating-point results can vary by runtime). Use `node train.cjs --write` to replace the embedded weights after changing the model. The second command checks 100 worlds and daily food accounting. The third exercises the page logic and HTTP server with a simulated Ollama endpoint, and the Speak button with a stand-in Whisper server. The chat test does not measure language model quality. To check real inference, run the app with Ollama and compare an answer with the displayed totals.
