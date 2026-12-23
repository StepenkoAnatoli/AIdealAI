# Aidal 0.008 preview

> **Record of the Qwen3 versions.** Qwen, llama.cpp and the model code were removed from the app in 0.009 (owner's decision, 23 December 2026). Files this page names, such as `android/native/`, the weight and adapter classes and their tests, are in commit 4aa224f and earlier; commands that need them no longer run on a later checkout.

## Install and verify

The preview uses a new local signing key and package `io.github.stepenkoanatoli.aidal.v8`, version code 11. It installs alongside older previews. Keep the old app to retain its chats, settings and model files. Download a model again for free-form chat. The library, lab and simulation work without one. No new Android permissions.

The supplied file has 9,421,961 bytes. SHA-256 is `45141c9dca3f46e63ec06ccaf00a81290adf6c8e239ff6809b0ba931627ac90d`. The signing certificate SHA-256 is `d94f889adfd1c6064923a29dc684775c005328c232bb50c8770f4d95b76e7912`.

The SDK checked v2 and v3 signatures, four-byte alignment and signature compatibility at APIs 26, 28, 33, 35 and 36. API 26 warned about the later v3 scheme and passed v2 verification. The compressed libraries target ARM64, ARMv7 and x86-64. Android 8 or newer is required. No phone installation, emulator boot or Maestro run was performed for 0.008. For an unexplained installer message use `adb install -r Aidal-0.008.apk` on a trusted computer to get the specific package-manager error. Keep Android security checks enabled.

Run `bash android/build.sh preview` with the SDK and native toolchain from [setup](README.md). The delivered build used the optional `AIDAL_NATIVE_APK` path to the [verified 0.007 preview](PREVIEW.md) to reuse its three unchanged native libraries and their two notices. The builder checks the entire old file hash before extraction. It compiles new Java code and assets from source. Local signing produces a different fingerprint on another machine.

## What the lab can answer

Use the lab in English or Hebrew. Country and food names retain their source spelling. Four snapshots cover 218 economies. Some figures are estimates and some fields are missing. The independent poverty and learning indicators use their own latest year during 2010–25. Coverage is 165 and 114 economies respectively. Use library search or ordinary chat for exact lookups, for example `learning poverty in KEN`. Simulated-world chats stay separate. Source details and reproduction instructions are in [evidence](evidence/README.md).

The offline index still contains 188 full lessons and 2,039 sections. The 12 new practice cases and numeric comparisons are separate. E5 suggests two related lessons per title. On 80 questions, the existing search returned the target first 59 times and in its top three 73 times. Quantized multilingual E5 on headings got 56 and 65. This is a comparison of these two configurations only.

## Comparing futures

In Generations each run holds one policy fixed. The comparison is against independent countries, or a federation when independence is selected. The two policies, two stress settings and four paired seeds produce 16 paths, each 50 years long. Population is a range. Rates pool people across four runs at the selected year. Child poverty uses children as its denominator. A missing denominator displays a dash.

Stress applies three hypothetical changes together. The share of normal trade is half plus half of prior mean trust. Each country loses up to 15% of its allocated tax receipts in proportion to its previous trust deficit. Each drought immediately following another multiplies the ordinary drought harvest by 0.85. These assumptions are illustrative, uncalibrated and combined. The experiment cannot identify one mechanism's individual effect. The lab's crop and cooperation cases are separate desktop calculations. No real-country policy recommendation follows from this simulation.

## Chat training and comparisons

The 0.007 Qwen3 0.6B adapter remains the default. Switch between stable, trial and off under Models. The trial updates rank-eight factors over 2,667 token IDs. It used 1,362 examples with 11,730 target tokens, including 380 parallel translation instructions from MASSIVE 1.1, 762 new synthetic examples and 220 earlier examples. Short dialogue, follow-ups, Hebrew, uncertainty, arithmetic and comparisons are represented. This is a small output adapter over a frozen model. It does not train the underlying language model or teach it all the lab data.

The final training schedule selected the first complete epoch by development loss. Development negative log likelihood on 28 examples rose from 2.4927 to 2.5007. The following teacher-forced reference perplexities are lower when the model assigns higher probability to the example replies. They do not measure factual accuracy. These are exploratory comparisons because previous runs informed the training schedule.

| Set | Replies | Frozen | Stable | Trial |
|---|---:|---:|---:|---:|
| Conversation test |32|19.18|15.40|15.33|
| Hebrew |12|36.03|27.32|27.44|
| Reasoning |12|11.96|7.54|7.49|
| General talk |12|62.74|38.39|38.37|
| External OASST1 |47|10.83|11.15|11.13|

In a separate [12-prompt short-answer check](dialogue/Duel.java), exact matches were 1 for frozen Qwen, 1 for stable, 0 for trial and 4 for DictaLM 3.0 1.7B Instruct Q4. Extra explanation, language or formatting can fail an otherwise correct answer. The common runner uses the app's prompt and file-name-based model handling, so results do not establish an overall model ranking. DictaLM is an external comparison only. No additional base model ships.

For long-term memory, a direct conflict between a current statement and a reviewed note prompts clarification. Recognized personal questions without an answer get an explicit acknowledgement. Older-turn retrieval prefers topical statements, still searches only user turns and retains the short-message limit. The [external stress test](evidence/README.md) shows considerable room for improvement.

## Reproduction

From android, first build host JNI with `bash native/build.sh host`. Use the 0.6B GGUF checked by Weights.java. Put MASSIVE and OASST1 in the input directory described in the evidence notes. With Java 21, Python and NumPy run the following commands.

```bash
bash dialogue/collect8.sh "$BASE" "$INPUTS"
bash dialogue/duel.sh "$BASE" 0
bash dialogue/duel.sh "$BASE" 1
bash dialogue/duel.sh "$BASE" trial
bash dialogue/duel.sh "$INPUTS/DictaLM.gguf" 0
```

Replaying training from the stored hidden states reproduced the corpus, trial weights and all five result CSVs byte for byte. The seeded trial replies also replayed exactly here. Floating-point libraries and hardware may affect other runs.

## Checks performed

| Command from repository root | Observed result |
|---|---|
| `bash android/test/check.sh` | 2,400 stress years, balanced trade and budgets, replay and cancellation passed. Includes existing 16,000-year accounting run and 255 direct memory checks. |
| `node knowledge/tool.cjs check` | knowledge ok, 87 subjects populated |
| `node --test chat.test.cjs evals/evals.test.cjs knowledge/knowledge.test.cjs search/search.test.cjs` | 40 passed, 0 failed |
| `node test.cjs` | Policy and village accounting checks passed. |
| `node android/test_questions.cjs` | Native answers checked against dashboard, 126 |
| `APK=… bash android/test/tools.sh` | 10000 budget tests passed. Also checked all 188 titles and dated lookups against the APK. |
| `bash android/test/android-check.sh` | OK (11 tests), Android 13 Robolectric with host JNI |
| `APK=… python android/test_apk.py` | 740 360 evidence lab passed. Dashboard and lab passed at four Chromium sizes, with both lab languages. |

Set APK to the absolute signed file path. See [test setup](PREVIEW.md) for test jar, weights and Chromium paths.
