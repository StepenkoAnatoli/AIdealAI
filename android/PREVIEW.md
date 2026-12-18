# AIdealAI 0.006 preview

Build with the SDK, NDK r27d and Java prerequisites in README.md. From the repo root run one of these.

| Command | Package | Target |
|---|---|---|
| `bash android/build.sh preview` | io.github.stepenkoanatoli.aidealai.preview5 | 64-bit ARM phone |
| `bash android/build.sh emulator` | io.github.stepenkoanatoli.aidealai.preview5 | x86-64 emulator |
| `bash android/build.sh release` | io.github.stepenkoanatoli.aidealai | ARM, requires the original signer to update stable |

The phone preview and stable app store downloads and chats separately. Leave the older installation in place. The phone output path is shared by release and preview builds. Check the package ID before distribution. The emulator filename ends in -x86_64.apk. Do not commit local keys or weights.

## Phone walkthrough

Open Chat and choose Explore without a model. Start **Generations** and choose **Run 25 years**. Compare the share of childhood years in poverty across the four policies. A separate five-year outlook also works without a download. Type a single English priority and choose **Read goal offline** to try the word reader. Use Change scenario to try Rent squeeze, Dry frontier and Clinic surge or select a classic scenario. See [the simulation assumptions](WORLDS.md). Select Qwen3 0.6B to try [the goal adapter](adapter/README.md) in a connected world.

The three classic scenarios remain available. Early industry scales initial skill by 0.65, multiplies earnings by 1.16 and changes the annual shock cost from 0.85 to 1.5. Open schools equalizes starting skill at 0.55. River valley retains the original equations. These are illustrative assumptions, not historical reconstructions. In World, choose a policy, compare counts, inspect Year by year and undo. Reset clears the current run and allows a scenario change. Timeline data is session-only.

Models shows storage requirements and partial downloads. Compare models shows relative file sizes. Only the four existing Qwen variants are offered on the phone. The other two are desktop research candidates.

## Verification

- `bash android/test/check.sh` compiles the simulation tests, benchmark and export. Run the Node checks in README.md as well.
- After `bash android/native/build.sh host`, use `bash android/test/android-check.sh`. Set TEST_JARS to an absolute directory containing JUnit 4.13.2, Robolectric 4.14.1 and transitive dependencies, extracted classes jars from AndroidX monitor 1.7.2 and espresso-idling-resource 3.6.1, and android-all-instrumented jars 13-robolectric-9030017-i7 and 15-robolectric-12650502-i7. WEIGHTS points to the absolute folder with verified Qwen3-0.6B-Q4_K_M.gguf. Layout captures go to build/screens.
- Run `python android/test_apk.py` with Playwright installed and CHROMIUM set to a compatible executable. It checks the ARM archive and embedded dashboard.
- For a device run, install the matching preview on a clean test profile. Use `maestro test android/test/flows`. These are deterministic manual-authored flows and need no AI service. They have not been replayed on hardware. For optional mobile-agent-testers exploration supply the emulator build with its custom APK inputs. Review any generated trace, replace volatile coordinates with element names and add a visible assertion before saving a regression. There is no automatic model-spending workflow.

## Recorded local checks

The ARM and x86-64 builds passed signature validation at API 26, 33, 35 and 36, zip alignment and 16 KB ELF LOAD alignment. The cross-compiler feature probe warned about armv8-a on the x86 host. The build targeted armv8-a and the packaged library identified as AArch64. Nine Android 13 Robolectric tests passed on Linux, including a real 0.6B reply, cancelled retry, AI vote, fixtures for switching models after restart, 150% Hebrew text, short layouts, partial download removal and manual scenarios. Dashboard checks passed at four viewport sizes. The Node tests passed, including 126 dashboard answer checks. The 1,000-step deterministic replay and file tests passed. Connected scenarios passed 16,000 simulated years with 64,000 outcomes, plus a separate 19,200-year policy sweep. The new Android tests cover goal recognition, correction, cancellation before enactment, history deletion, simulation record retrieval, a new seed and all connected scenarios. The Generations suite additionally covers 6,000 fixed-policy years, 6,000 years under changing governments and 48,000 one-year outcomes. Memory checks cover fact review, correction, deletion, persistence and a legacy 20-turn history fixture. No emulator or real phone was used.

The phone package, signer and increasing version code (8 to 9) allow an update of the supplied 0.005 build. Retain existing installations and choose Update. Fresh installs need a model for conversation. Select Qwen3 0.6B for both adapters. No model is required to compare outcomes in World.

Physical installation, real keyboard resizing, on-device speed, RAM pressure, real network interruptions, emulator boot and Maestro playback remain unverified. The local preview signer is distinct from the original. No private signing material is included.

## Preview identification

The phone build SHA-256 is `38d44041e021b4b8a6f2fb5c7c30bc53485ff6f9bec30b37459b802660623d5d`. The certificate SHA-256 is `b290de4c358c900fdf1c00a09113ab4813cf9cae0b8f2750f738e692ee1e42ce`. API 26 verification produced a warning about the later v3 signature scheme. The signature check succeeded. The emulator build SHA-256 is `17d3c5d0f9734107690be17ec761e7e12fee21cc72793585ebdfa8f43b5b4fd9`. A fresh local signing key produces different digests.

Under Models, open Compare models and scroll below the storage chart to see the six desktop results. The smallest Qwen variant uses a trained goal interpreter on connected worlds. Classic worlds retain the direct vote warning. The model remains available for local conversation and supervised experiments.

## Historical 0.004 chat recall test

On the desktop JNI engine, all four verified phone models completed a direct vote on reducing hunger and then answered a question asking which policy they chose. This single case used Dry frontier, seed 73. It bypasses the adapter deliberately. It tests recall, without assuming the selected policy was good.

| Model | Direct vote | Raw reply named the vote |
|---|---|---|
| 0.6B | Independent countries | No, it named Education compact |
| 1.7B | One federation | Yes |
| 4B | Education compact | Yes |
| 8B | Joint safety pact | Yes |

The Android conversation now uses the attached simulation record directly for supported English questions such as “Which policy did we choose?” and “How many people went hungry?” The response label says **World record**. Tap **Check simulation record** in the conversation to compare other replies with the original. Open-ended responses can still be wrong.

To reproduce the raw model check after compiling the offline suite and host JNI, run from android/ with WEIGHTS pointing to the directory containing all four files.

```sh
java -Djava.library.path="$PWD/build/host" -cp build/check io.github.stepenkoanatoli.aidealai.PhoneModels "$WEIGHTS"
```
