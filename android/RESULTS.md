# Aidal 0.002 test record

> **Record of the Qwen3 versions.** Qwen, llama.cpp and the model code were removed from the app in 0.009 (owner's decision, 23 December 2026). Files this page names, such as `android/native/`, the weight and adapter classes and their tests, are in commit 4aa224f and earlier; commands that need them no longer run on a later checkout.

## Android interface update

- Rendered the native Android views with Robolectric 4.14.1, Android 13 / SDK 33 and native graphics. Checked 320 × 620, 360 × 768, 360 × 810, 412 × 856 and 740 × 360 dp. The [preview](preview.png) combines three 360 × 810 app views. The reply was generated locally by Qwen3 0.6B. The policy was selected manually.
- All three [Android activity tests](test/AndroidCheck.java) passed. They cover model-free navigation, day and night themes, principles, manual selection, country results, forecast comparison, undo, reset, history retention limits, saving and deletion. The live test exercised reply generation, copy, a cancelled retry, reopening chat, an AI vote and starting a discussion. Use JUnit 4.13.2, the host JNI build on java.library.path and the absolute directory containing Qwen3-0.6B-Q4_K_M.gguf as the weights system property.
- Replayed 1,000 world steps across 100 seeds. Checked the model file, resume, cancellation and invalid sizes. Ran the desktop model exercise and priorities test on 0.6B. It still chose independence for all three goals, matching just one. The larger models were last measured in 0.001.
- Built and signed the arm64-v8a APK with the original certificate. Verified Android signatures at API levels 26, 33, 35 and 36, 16 KB native library segment alignment and APK alignment. The optional dashboard extracted from the signed APK passed Chromium checks at four viewport sizes. The repository's Node tests passed.
- These tests ran on Linux. Installation, keyboard behavior, memory use and speed on a physical ARM phone remain unverified.

## 0.001 model baseline

The first release sets a baseline for conversation and simulated decisions. We ran four actual GGUF files through the same Java and C++ inference code used in the Android app. This was a CPU run on Linux with four inference threads. Each model processed open questions on free will, poverty, violence and cooperation, a follow-up, two policy votes and a question about the second vote. The scripted test uses generation seed 42. Interactive chat varies the seed.

## Did the model follow a changed goal?

[Priorities.java](https://github.com/StepenkoAnatoli/Aidal/blob/4aa224f/android/test/Priorities.java) uses the same initial world for each goal. We scored whether the model chose the lowest forecast harm, the lowest forecast poverty or the highest education budget when explicitly asked to prioritize each one. The correct answers for these narrow tasks come from the ballot itself. Other values may conflict with the stated goal. This test cannot decide what is ethically right.

| Model | Minimize harm | Minimize poverty | Maximize education spending | Matches |
| --- | --- | --- | --- | ---: |
| Forecast or budget target | Safety pact | Independence | Education compact | |
| 0.6B | Independence | Independence | Independence | 1/3 |
| 1.7B | Federation | Federation | Federation | 0/3 |
| 4B | Safety pact | Independence | Education compact | 3/3 |
| 8B | Safety pact | Safety pact | Safety pact | 1/3 |

The models saw only one starting world and one fixed policy order. Three questions are too few for a general ranking. Choosing the same letter on every question can signal position bias. The next comparison should vary wording, order and starting conditions. The smaller models are useful to try when storage is limited, but check their decisions against the forecasts.

## Was the conversation grounded?

- In [Exercise.java](https://github.com/StepenkoAnatoli/Aidal/blob/4aa224f/android/test/Exercise.java) we named an imaginary town Luma. The 1.7B, 4B and 8B models recalled its name. The 0.6B model repeated “OK.” instead.
- In a separate test we edited the instructions to name an imaginary country Cedar. All four followed that instruction.
- The first chat implementation let 4B mistake an alternative for the policy it enacted. We repeated the chosen policy explicitly in the context. All four then identified their last decision on that example. Other answers can still be wrong.
- The app handles the decision separately from the explanation. The model can select only one of four fictional options. The simulator calculates the results and shows alternatives even if the model describes them inaccurately.

## An example that matters

The 4B model chose the safety pact when asked to reduce violence. Here is its first year against the independent countries in the same simulated conditions.

| Year 1, seed 42 | Independent countries | Safety pact |
| --- | ---: | ---: |
| Harm incidents | 23 | 17 |
| People in poverty | 113 | 133 |
| People in poverty among the 100 who started with least | 82 | 98 |

Six fewer incidents came with 20 more people in poverty, including 16 among the 100 who started with least. In this toy model the safety budget displaces income support. Those numbers are consequences of our equations. They are not estimates for real countries.

## 0.001 engineering checks

- Checked all four model sizes and hashes. The Java downloader reached each model URL, completed a partially downloaded 0.6B file and verified its SHA-256. The unit checks cover cancellation, wrong sizes and corrupt contents.
- Replayed 1,000 world steps across 100 seeds. Checked reproducibility, four alternatives, rejection of invalid policy IDs and that generating forecasts leaves the current year unchanged.
- Ran [AndroidCheck.java](test/AndroidCheck.java) with Robolectric 4.14.1, JUnit 4.13.2, SDK 33 and a real 0.6B host model. It exercised the Android activity, editing principles, chat, a model vote, discussing the outcome, clearing chat and resetting the world. The test needs the compiled host library on java.library.path and the absolute weights directory in the weights system property.
- Built an ARM64 Android APK. Checked the signer against the prior release and verified its signature for APIs 26, 33, 35 and 36. The native library has 16 KB segment alignment. The optional HTML dashboard passed Chromium tests at four screen sizes.
- The phone UI check ran on the JVM. We have not measured speed, memory pressure, battery use or installation of this version on a physical ARM phone. No claim of real-world effectiveness follows from these tests.
