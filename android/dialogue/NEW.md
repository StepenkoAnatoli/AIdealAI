# Continuing the Qwen3 0.6B chat adapter in 0.007

The previous rank-eight adapter was expanded from 1,799 to 2,107 token IDs and initialized with its deployed weights. The Qwen3 base stays frozen. The 0.007 run added 605 synthetic training examples to the earlier 762 and replayed 64 older ones, giving 669 replies and 7,406 target tokens in this update. Examples include Hebrew conversations, common translations, clarification, arithmetic, order comparisons and corrections. Many share a template. None come from private chats.

Adam sampled 192 positions per update with a penalty for leaving the previous weights. The 28 development replies contained 325 target tokens. Development selected step 240 of 300 and strength 1.0 after quantization. The development loss was 2.493, compared with 2.516 in a second trial that favored general English messages. We kept the first fit. Both trials accessed the same small evaluation sets, so these results need an independent replication.

## Results

Perplexity on supplied reference answers, lower is better. All three projections use the same hidden states. The final column counts prompts where 0.007 beat 0.006.

| Set | Frozen Qwen | 0.006 | 0.007 | Better |
| --- | ---: | ---: | ---: | ---: |
| [Original](test7.csv) | 19.18 | 14.78 | 15.40 | 14/32 |
| [Hebrew](hebrew7.csv) | 36.03 | 29.98 | 27.32 | 8/12 |
| [Reasoning](reason7.csv) | 11.96 | 8.64 | 7.54 | 8/12 |
| [Conversation](talk7.csv) | 62.74 | 37.80 | 38.39 | 6/12 |
| [OpenAssistant](external7.csv) | 10.83 | 11.18 | 11.15 | 25/47 |

The 10,000 paired bootstrap resamples give 95% relative perplexity intervals of 0.772–0.988 for reasoning and 0.841–1.002 for Hebrew. Uncertainty is large. These scores measure prediction of wording, not correctness. English results are mixed, including regressions. The public set is the same selected sample documented in the [0.006 study](README.md).

The [generation probe](Probe.java) compares frozen and tuned replies at the same seed without app logic. The [paired outputs](samples7.tsv) use 0 for the frozen model and 1 for the fitted adapter. The tuned model rejected the false claim that every fruit is a pear, but still repeated a Hebrew greeting, mishandled a polite rewrite and failed to subtract expenses in a budget question. The app separately labels its phrasebook, conversation helpers, memory lookups and checked calculations. The budget and greeting failures motivated regression cases. These helpers are not part of the model scores.

## Reproduction

Use a clean checkout with the prerequisites from [0.006](README.md). Save the previous ChatWeights.java before extracting features. The script replaces the generated Java weights and scores. Host floating-point and batching differences can change the outcome.

```sh
mkdir -p android/build
git show c15e3ee0b5cd8b4336737d198dabcb9a67ad88c2:android/src/ChatWeights.java >android/build/prior.java
curl -fL https://huggingface.co/datasets/OpenAssistant/oasst1/resolve/fdf72ae0827c1cda404aff25b6603abec9e3399b/2023-04-12_oasst_ready.messages.jsonl.gz -o android/build/oasst.gz
bash android/dialogue/reproduce.sh "$BASE" android/build/oasst.gz android/build/prior.java
```

The recorded host run collected training features on four workers in contiguous slices with boundaries 0, 168, 336, 504 and 669. Each worker used a single CPU thread. Features were joined in original order after verifying identical vocabulary headers. The default script collects in sequence.
