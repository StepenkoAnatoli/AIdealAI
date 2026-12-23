# Model comparison · 0.003

> **Record of the Qwen3 versions.** Qwen, llama.cpp and the model code were removed from the app in 0.009 (owner's decision, 23 December 2026). Files this page names, such as `android/native/`, the weight and adapter classes and their tests, are in commit 4aa224f and earlier; commands that need them no longer run on a later checkout.

The same desktop CPU engine ran six checksum-verified Q4_K_M files. Each model saw one fictional starting world, seed 10000, with four forecasts. For each goal, the four policy rows rotated through all letter positions. One point means the selected policy tied for best on the requested metric using only the displayed numbers. Higher education share wins, the three other metrics are minimized.

| Model | Harm | Poverty | Education | Lowest starters | Total / 16 | Same policy in all rotations / 4 goals |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3 0.6B | 1 | 1 | 1 | 1 | 4 | 0 |
| Qwen3 1.7B | 1 | 0 | 3 | 0 | 4 | 0 |
| Qwen3 4B Instruct 2507 | 2 | 2 | 4 | 3 | 11 | 1 |
| Qwen3 8B | 4 | 0 | 1 | 3 | 8 | 2 |
| Falcon H1 1.5B Instruct | 0 | 0 | 2 | 0 | 2 | 0 |
| Olmo 3 7B Instruct | 3 | 2 | 4 | 3 | 12 | 1 |

See [all 96 observations](test/observations.csv). The order column is a string of policy IDs in display order. Position and policy are zero-based. Regret is the gap to the best forecast in the goal's own units. Timings are affected by other work on this host. These are constrained next-letter choices, not free-form responses. The 7B model changed its selected policy for three of four goals when rows moved. One more correct response than Qwen3 4B is weak evidence. Keep the phone catalog unchanged. A direct numeric rule gets 16/16 by construction. Use it for exact numeric questions, not as a substitute for judging competing ideals.

## Reproduce

From the repository root set JAVA_HOME and run `WORLDS=1 bash android/test/ballots.sh /absolute/path/to/model.gguf`. Use the filenames and SHA-256 entries in src/Weights.java and test/Ballots.java. Extra models come from [TII](https://huggingface.co/tiiuae/Falcon-H1-1.5B-Instruct-GGUF/tree/0d3a6cfe25fb4eeab0153fb8623aac5b69d6bd0a) and [Bartowski's Olmo quantization](https://huggingface.co/bartowski/allenai_Olmo-3-7B-Instruct-GGUF/tree/0d00999146ae9606a15cf049858a2ccf46fe0706). A run without a file selects the first position as a control. Fifty worlds of that control matched 207/800 targets including ties. Larger runs alternate wording and vary prior years.

## Structured learning experiment

Learn.java fits 16 linear weights using normalized forecast columns and a known goal ID. It uses 1,200 training seeds from 20000 and 500 separate evaluation seeds from 40000 across all three scenarios. It matched 500, 488, 500 and 495 of 500 respectively. Always choosing independence matched 0, 146, 0 and 178. A direct comparison is exact and simpler. This experiment has privileged structured inputs and is not a language model or an ethical ranking.

After check.sh run `java -cp android/build/check io.github.stepenkoanatoli.aidal.Export > worlds.json`. The 500 new forecast records yielded 7,176 training and 800 held-out preference examples in the companion data compiler. No chat model was fine-tuned.

## Follow-up on position bias

In a [five-world repeat](test/position.csv) with alternate wording, Qwen3 0.6B selected A on all 80 ballots, matching 20/80 targets. The first 16 repeat the original setup. Do not rely on this model to select a policy. Use manual comparison instead.
