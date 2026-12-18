# AIdealAI 0.004 goal adapter

In **Models**, select Qwen3 0.6B. In **World**, start Trading coast, Dry frontier or Clinic surge. Write a priority in English and tap **Interpret my goal**. Use the goal selector to correct the label. The five-year comparison uses simulation results. Only a separate tap advances the year. **Compare five years** works without a language model.

## What was trained

The base is the [Unsloth quantization of Qwen3 0.6B](https://huggingface.co/unsloth/Qwen3-0.6B-GGUF), Q4_K_M, SHA-256 `ac2d97712095a558e31573f62f466a3f9d93990898b0ec79d7c974c1780d524a`. The app verifies the file before opening it. The APK includes the trained factors and requires a separate 397 MB base download. Larger models and the three classic worlds retain direct votes.

For the fixed English goal prompt in [LocalAI](../src/LocalAI.java), llama.cpp b6500 returns the final 1,024-dimensional hidden vector and the next-token logits for A through H. The app adds a rank-six residual to these eight rows of the language model output projection. With hidden row h and frozen scores z the calculation is `z + [h,1] A B`. A is 1025 × 6 and B is 6 × 8. Both matrices were trained with cross-entropy and full-batch Adam for 400 steps on CPU, with training-only centering and scaling folded into A. The frozen quantized base stays unchanged. [GoalWeights.java](../src/GoalWeights.java) contains 6,198 float32 values, 24,792 decoded bytes, SHA-256 `341f2841d5f516229a1a23a8d00a8398455c4e0d801d5a90d934fd787972d4bc`.

This is a constrained language model output adapter. It changes goal recognition only. It does not train chat, memory, policy decisions or a foundation model. The eight labels are assigned in the fixed order below. Editable principles steer direct votes and chat. The adapter gets only the priority, without history or principles.

## Evaluation

All examples are synthetic English requests written for this experiment. First fit used the first 288 rows of [train.tsv](train.tsv), built from 96 phrases with three variations each. The second added 112 more varied examples after inspecting [dev.tsv](dev.tsv). Both fits got 60/80 on development. The second raised the weakest category from 5 to 6 out of 10 and flagged 12 rather than 7 of its 20 errors with a top-two logit gap below one. See [first](first.csv) and [second](second.csv) development predictions. The shipped second fit matched 400/400 training labels. The final [test.tsv](test.tsv) was written separately after model selection. There are no exact repeated queries across splits. Related ideas and language recur. These are small internal tests, with no independent human labels.

| ID | Priority | Frozen / 10 | Adapted / 10 |
|---|---|---:|---:|
| 0 | Poverty | 10 | 6 |
| 1 | Safety | 0 | 9 |
| 2 | Opportunity | 0 | 10 |
| 3 | Hunger | 1 | 9 |
| 4 | Jobs | 8 | 8 |
| 5 | Health | 0 | 4 |
| 6 | Education | 0 | 7 |
| 7 | Balance | 0 | 9 |
| | **Total** | **19/80** | **62/80** |

The [paired predictions](predictions.csv) compare the same prompt and hidden state before and after adding the residual. The adapter corrected 47 answers and broke four formerly correct poverty answers. It missed six health requests. It flagged 14 close calls including seven errors, leaving eleven unflagged errors. The margin is a heuristic, not a calibrated probability. Both cold and cached runs produced the same 80 rows on the test host. A repeat fit reproduced the shipped weights byte for byte there. Other CPUs and library versions can differ. These scores cannot be compared with the old policy vote benchmark. There is no assessment of multilingual, out-of-scope or hostile requests. An unsupported request will still get one of eight labels. Always review the result.

## Word reader for close calls

[GoalWords](../src/GoalWords.java) is a naive Bayes reader that needs no language model. It counts words, word pairs and four-letter pieces of each word in the 400 training and 80 development requests, which [examples.py](examples.py) embeds in [GoalExamples.java](../src/GoalExamples.java). When the adapter's top two scores are less than one apart, the app takes the reader's label instead. Every other answer stays with the adapter. The reader was tuned on development with only the training rows: alone it got 62/80 there and as a tiebreaker it raised the adapter from 60 to 65. That setting was fixed before one look at test.

| ID | Priority | Adapted / 10 | Words alone / 10 | Combined / 10 |
|---|---|---:|---:|---:|
| 0 | Poverty | 6 | 7 | 5 |
| 1 | Safety | 9 | 7 | 9 |
| 2 | Opportunity | 10 | 8 | 10 |
| 3 | Hunger | 9 | 8 | 9 |
| 4 | Jobs | 8 | 8 | 9 |
| 5 | Health | 4 | 7 | 5 |
| 6 | Education | 7 | 9 | 8 |
| 7 | Balance | 9 | 8 | 9 |
| | **Total** | **62/80** | **62/80** | **64/80** |

On test the tiebreaker fixed five answers and broke three. [words.csv](words.csv) adds both new columns to the recorded predictions. The reader alone matches the adapter's total, but it only knows the vocabulary of these synthetic examples, so it is a tiebreaker and not a replacement. Health remains the weakest goal.

## Reproduce from the repository root

Use the host prerequisites in [the build guide](../README.md), Python with NumPy (tested with 2.3.5), and the exact GGUF above. No API key or GPU is required. The native build downloads the pinned llama.cpp source if missing. Point LLAMA_SRC at an existing checkout for offline execution.

```sh
bash android/adapter/run.sh "$BASE" score
diff android/adapter/predictions.csv android/build/score.csv
bash android/adapter/run.sh "$BASE" cold
diff android/adapter/predictions.csv android/build/cold.csv
# Refit overwrites src/GoalWeights.java in the checkout
bash android/adapter/run.sh "$BASE" train
diff android/adapter/predictions.csv android/build/train.csv
# Word reader, from android/, no base model needed
cd android && python3 adapter/examples.py
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d build/words src/{GoalWeights,GoalAdapter,GoalExamples,GoalWords}.java adapter/Words.java
java -cp build/words io.github.stepenkoanatoli.aidealai.Words | diff adapter/words.csv -
```

The normal offline CI verifies the factor digest, residual arithmetic, split separation, counts and recorded scores. It does not download a base or run inference. Changing the adapter intentionally also requires rerunning the score and updating the regression fixtures and UI.
