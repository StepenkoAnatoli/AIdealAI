# Local conversation training in 0.006

> **Record of the Qwen3 versions.** Qwen, llama.cpp and the model code were removed from the app in 0.009 (owner's decision, 23 December 2026). Files this page names, such as `android/native/`, the weight and adapter classes and their tests, are in commit 4aa224f and earlier; commands that need them no longer run on a later checkout.

[See the current 0.007 training run and reproduction instructions](NEW.md). Check out commit c15e3ee before using the historical commands below.

Select **Models → Qwen3 0.6B**. The verified 397 MB download supplies the frozen base. Toggle **Chat adapter** to compare the original and tuned model. Other Qwen sizes do not use the adapter. The [World classifier](../adapter/README.md) and [memory](../MEMORY.md) are separate. Saved user data never enters training.

## Data and method

| Split | Responses | Target tokens |
| --- | ---: | ---: |
| Training | 762 | 8,740 |
| Development | 16 | 183 |
| Original test | 32 | 450 |
| Selected OpenAssistant replies | 47 | 1,349 |

[expand.py](expand.py) combines the previous 101 examples with 46 [new conversations](conversation.tsv) and 615 programmatically generated examples. They cover short explanations, personal planning, clarification, empathetic responses, rewriting, arithmetic, translation, Hebrew exchanges and multi-turn corrections. Many use the same structure with different details. Exact training contexts are checked against development and test. These are small synthetic sets. The original 32 test prompts were already known from 0.005.

For an additional external check, we selected 47 short English first-turn pairs from the [OpenAssistant OASST1 ready messages](https://huggingface.co/datasets/OpenAssistant/oasst1) using language, length and quality filters followed by manual selection. The [message IDs](external.ids) fix the sample before fitting. These are public human responses, used only for evaluation. They are neither an official benchmark split nor independently graded for accuracy. One additional candidate exceeded the host trainer's 63-token reply limit and was excluded before training. The repository stores IDs and loss totals only.

[Collect.java](Collect.java) uses the local llama.cpp engine and the app's initial chat prompt. Each row alternates user and assistant turns. Only the final assistant response, including the end token, contributes to loss. The phone applies a rank-eight correction to 1,799 output logits at each generation step. It clips corrections to two logit units in either direction before sampling. The two quantized matrices, scales and token IDs occupy 29,856 decoded bytes.

[fit.py](fit.py) trains against the entire base vocabulary normalization. Each Adam batch contains 192 positions drawn from the full set and 64 from the original 1,540 target tokens to retain coverage of varied tasks. Every ten updates it compares four strengths on development after quantization. The selected checkpoint was step 320 of 400 at strength 1.0. Repeating the fit on the same extracted features reproduced the weight file byte for byte on this host.

## Evaluation

[compare.py](compare.py) applies both versions' deployed weights to the same frozen hidden states. Perplexity measures how well the model predicts a supplied reply with earlier reference tokens provided. Lower is better. A change does not establish whether a freely generated answer is accurate or useful.

| Reference replies | Frozen Qwen | 0.005 | 0.006 | Improved over 0.005 |
| --- | ---: | ---: | ---: | ---: |
| [Original test](test6.csv) | 19.18 | 15.32 | 14.78 | 20 of 32 |
| [Selected OpenAssistant](external6.csv) | 10.83 | 11.29 | 11.18 | 29 of 47 |

Both averages improved slightly over 0.005. Frozen Qwen still scored best on the external set. The [paired bootstrap](uncertainty.py) resamples prompts 10,000 times. The 95% intervals for the 0.006 to 0.005 perplexity ratio are 0.896–1.041 and 0.952–1.030 respectively. Both include 1, so these samples cannot establish a general improvement.

The [64 generated replies](samples6.tsv) compare frozen Qwen (mode 0) and the new adapter (mode 1) with the same seed per prompt and no Android memory lookup. In case 6 the adapter suggests practicing a speech with a friend. It remembers the dog's name in case 25. It changes the request's meaning in the polite rewrite in case 10 and mistranslates “good night” into Hebrew in case 23. In case 26 it repeats the user's city as its own. Use the adapter toggle to compare answers, especially for translation.

## Reproduce

Use a clean checkout. From the repository root, set BASE to the verified Qwen3-0.6B-Q4_K_M.gguf path. Install Python with NumPy and the toolchain from [the build guide](../README.md). The following procedure overwrites the generated Java weights and score files. CPU and library differences can change outputs.

```sh
mkdir -p android/build
git show fa7402c63f2476e1b8800f36ef2a3419a985194f:android/src/ChatWeights.java >android/build/prior.java
curl -fL https://huggingface.co/datasets/OpenAssistant/oasst1/resolve/fdf72ae0827c1cda404aff25b6603abec9e3399b/2023-04-12_oasst_ready.messages.jsonl.gz -o android/build/oasst.gz
bash android/dialogue/reproduce.sh "$BASE" android/build/oasst.gz android/build/prior.java
```

Files results.csv and samples.tsv preserve the historical 0.005 results.
