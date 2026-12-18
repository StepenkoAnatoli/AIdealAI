# AIdealAI 0.005 goal adapter

In **Models**, select Qwen3 0.6B. In **World**, start Trading coast, Dry frontier Clinic surge or Rent squeeze. Write a priority in English and tap **Interpret my goal**. Use the goal selector to correct the label. The five-year comparison uses simulation results. Only a separate tap advances the year. **Compare five years** works without a language model.

## What was trained

The base is the [Unsloth quantization of Qwen3 0.6B](https://huggingface.co/unsloth/Qwen3-0.6B-GGUF), Q4_K_M, SHA-256 `ac2d97712095a558e31573f62f466a3f9d93990898b0ec79d7c974c1780d524a`. The app verifies the file before opening it. The APK includes the trained factors and requires a separate 397 MB base download. Larger models and the three classic worlds retain direct votes.

The [World goal adapter](../src/GoalAdapter.java) reads a final 1,024-dimensional hidden vector and the logits for A through H from the frozen model. [Training](fit5.py) adds a rank-eight correction to those eight scores using 300 full-batch Adam updates on 592 examples. Each of health and poverty has 98 examples, each other goal has 66. The earlier 400 training examples are included. A second ridge regression learns weights for whole words and character sequences of length three to five. Whole words get triple feature weight before normalization. The lexical correction is scaled by eight and its weights stored as signed bytes. Neither path uses personal chats. [Conversation training](../dialogue/README.md) is separate.

## Evaluation

On [120 new English goals](fresh.tsv) the frozen model scored 36/120. Compare [0.004](old-fresh.csv) and [0.005](new-fresh.csv) on the same inputs and hidden states. Two previously correct answers regressed. The test gives extra weight to health and poverty. The examples are synthetic, written for this project, and share concepts with training. No prompts are identical across these splits.

| Goal | 0.004 | 0.005 |
| --- | ---: | ---: |
| Poverty | 20/30 | 27/30 |
| Safety | 5/10 | 8/10 |
| Opportunity for the lowest starters | 9/10 | 7/10 |
| Hunger | 7/10 | 8/10 |
| Jobs | 8/10 | 8/10 |
| Health | 21/30 | 29/30 |
| Education | 5/10 | 9/10 |
| Balance | 9/10 | 9/10 |
| Total | 84/120 | 105/120 |

A separate [stress test](contrast.tsv) asks which priority should win in 12 pairs of competing requests. On these 24 prompts the frozen model got 12, [0.004](old-contrast.csv) got 4 and [0.005](new-contrast.csv) got 11. The lexical features discard word order. The combined model can miss emphasis or negation. Express one goal at a time. The top-two gap warning is a heuristic. Even unsupported requests receive a label. Check it or select your own.

On the previously seen 80-item benchmark the same comparison gave 19, [62](old-test.csv) and [76](new-test.csv) correct. This set informed the choice to focus on health and poverty. Keep it for regression checks. The older train.py and predictions.csv are historical files for 0.004.

## Reproduce from the repository root

Use the host prerequisites in [the build guide](../README.md), Python with NumPy, and the exact GGUF above as BASE. To reproduce the older scorer, run Score and GoalAdapter from the 0.004 checkout with build/fresh.bin and adapter/fresh.tsv from this checkout as its two arguments.

```sh
bash android/adapter/run.sh "$BASE" fresh
diff android/adapter/new-fresh.csv android/build/fresh.csv
bash android/adapter/run.sh "$BASE" contrast
diff android/adapter/new-contrast.csv android/build/contrast.csv
bash android/adapter/run.sh "$BASE" cold
diff android/adapter/new-test.csv android/build/cold.csv
# Refit overwrites src/GoalWeights.java
bash android/adapter/run.sh "$BASE" train
diff android/adapter/new-test.csv android/build/train.csv
```

The offline suite checks the shipped factors, residual arithmetic, split separation and recorded scores. Rebuilding weights on another CPU or library version can produce numerical differences.
