# General conversation training in 0.005

Choose **Models → Qwen3 0.6B** and download the verified 397 MB file. Its **Chat adapter** switch is on by default. Replies say **Tuned** when enabled. To compare, start separate conversations with the same prompt. Random sampling can change the answer even with the same model. The other three models keep their original weights. Chat tuning does not change a direct policy vote or World classification.

## What the phone runs

The frozen [base model](../adapter/README.md) still produces all tokens. A trained, rank-eight output projection reads its final hidden state at each decoding step. It adjusts 663 vocabulary logits by at most two units each, before sampling. All other logits stay unchanged. The APK stores two int8 matrices with per-column scales. Training used synthetic examples written for this project, including everyday questions, support, planning, writing, short factual answers and follow-ups. User conversations stay out of training.

[Collect](Collect.java) uses teacher forcing on the host with the same chat template and initial ideals as the app. Each TSV line alternates user and assistant turns. Only the final assistant answer including its end token contributes to loss. The adjusted vocabulary comes from training replies only. [fit.py](fit.py) computes cross-entropy using the entire base vocabulary normalization, accounting for the probability mass of unchanged tokens. It fits both factors with Adam. Every five updates it compares four strengths on development data after quantization. Step 90 and strength 1.0 won.

| Split | Responses | Target tokens |
| --- | ---: | ---: |
| [Training](train.tsv) | 101 | 1,540 |
| [Development](dev.tsv) | 16 | 183 |
| [Test](test.tsv) | 32 | 450 |

## Results and limitations

[Reference reply perplexity](results.csv) fell from 19.18 to 15.32 with 26 of 32 individual references receiving higher likelihood. This measures how well a model predicts the supplied wording. It cannot establish general factual accuracy. The test is small, synthetic and mostly English.

The [64 sampled responses](samples.tsv) use the same seed for both sides of each prompt. Mode 0 is the frozen model and mode 1 is tuned. Neither hit the 320-token cap. On question 2 the tuned response identified sunlight as the source of moonlight more directly. On 10 it failed to rewrite a request. On 25 it lost the dog's name. Both versions translated “good night” into Hebrew incorrectly on 23. Multi-turn recall, translation and instructions remain unreliable. The next evaluation should include independently written and graded conversations.

## Reproduction

From android/ with BASE pointing to the verified file, the host toolchain from [the build guide](../README.md) and Python with NumPy, use a clean working copy. Fitting overwrites the shipped ChatWeights.java and results.csv. Generated samples can vary across processors and library versions.

```sh
bash native/build.sh host
bash dialogue/run.sh "$BASE" Collect train dev test
OPENBLAS_NUM_THREADS=1 python3 dialogue/fit.py
bash dialogue/run.sh "$BASE" Sample > build/replies.tsv
```
