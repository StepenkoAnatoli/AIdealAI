# Aidal 0.008 preview

> This app runs Qwen3 weights with two adapters through llama.cpp. It is a separate product that uses an external model and does not run the Aidal model, which is trained from scratch in `model/` ([POLICY.md](../POLICY.md)).

[Build and test 0.008](UPDATE8.md) · [Earlier preview](PREVIEW.md) · [Benchmark](COMPARISON.md)

## Previous stable release 0.002

[Download the Android app](https://github.com/StepenkoAnatoli/Aidal/raw/refs/heads/main/android/releases/Aidal-0.002.apk) · [Checksums](releases/SHA256SUMS) · [Test results](RESULTS.md)

## On your phone

> **Renamed (23 December 2026).** The app was AIdealAI; it is now **Aidal**, with the package id `io.github.stepenkoanatoli.aidal` and a new signing key (alias `aidal`). Phones treat it as a different app: uninstall the old AIdealAI app first if you no longer need its data. Builds from now on need the native library built from source (`android/native/build.sh`); reusing an older APK's library no longer works. The old signer in `$HOME/.aidealai-android` is no longer used; the first build makes a new one in `$HOME/.aidal-android`. Keep both folders private. The released 0.001 to 1.0.1 files were renamed `Aidal-*.apk`, but only the file names changed (`SHA256SUMS`): inside, each is still the old app, and installs as it always did:
>
> | File | Installs as | Package id | Signed with |
> | --- | --- | --- | --- |
> | `Aidal-0.001.apk`, `Aidal-0.002.apk`, `Aidal-1.0.0.apk`, `Aidal-1.0.1.apk` | AIdealAI | `io.github.stepenkoanatoli.aidealai` | the old key (SHA-256 `561D448B…`) |
>
> An app called Aidal, with the new package id and key, comes only from a build of this branch or later.

1. Open the APK on an ARM64, ARMv7 or x86-64 device with Android 8 or newer. That is the 0.008 APK, which you build from source (`android/build.sh`); the published 0.002 APK runs on ARM64 only (below). Tap **Install**. See [Android’s installation guide](https://support.google.com/android/answer/9457058) if prompted about the source.
2. This preview installs separately and starts with empty storage. Keep earlier separate installations to retain their data. Use Wi-Fi and choose **Qwen3 0.6B** for both trained adapters. Tap **Download** for the suggested model or choose **Models** to change it. Keep the app open. The first download is large. You only need one model.
3. Try **Chat** with a question of your own. A useful starting point is “If people are born with very different resources, what can society change without taking away their freedom?”
4. Edit **Ideals** and save. That starts a fresh conversation. Open **World**. Tap **Compare five years** without a download. With Qwen3 0.6B on a connected world, tap **Interpret my goal** and review the goal. Other models offer **Let AI choose**. You can also tap **Choose a policy myself** with or without a model.

**0.002** follows the first chat release, 0.001. The earlier 1.0.x numbers belonged to the dashboard prototype. Android uses a higher internal version code (4) and the same signing certificate for this upgrade. This release ships an arm64-v8a library. It cannot run on a 32-bit Android system or an Intel emulator.

## Explore the app

![Native Android views showing the chat home, a Qwen3 0.6B reply and a manually selected policy](preview.png)

- **Chat** uses the [conversation adapter](dialogue/README.md) by default with Qwen3 0.6B. Toggle it under Models. Chat has a fixed message box. The pencil starts a new conversation, the clock reopens chats and the moon switches themes. The model name opens the model list. Copy a response or use the circular arrows to regenerate the latest one. Stopping a retry restores the original response.
- **History** keeps the 16 most recent chats and up to 48 exchanges in each. Use [Saved memories](MEMORY.md) for facts you want to use across chats. Tap **Save on this phone** to retain them between sessions. Turning it off removes the stored copy after confirmation. The trash icon removes one conversation. A saved conversation about a simulation includes that year's results.
- **World** starts in Generations with 300 people in 120 households. Choose one policy for 25 years and compare childhood poverty against three other paths. World also shows how the budget is split before you choose. After a decision, switch between poverty and harm counts. Each comparison uses the same events. Tap **View forecast and countries** to compare the selected forecast with its outcome. **Undo last year** replays earlier choices so you can try a different one. **Discuss this year** starts a separate conversation with the results attached. The world itself stays in memory for this session.
- **Ideals** accepts your own text and optional suggestions. Save to apply it. The model can still ignore a principle or get an answer wrong.

## Which model?

| Model and download source | Exact parameters measured | Download | Tradeoff |
| --- | ---: | ---: | --- |
| [Qwen3 0.6B](https://huggingface.co/unsloth/Qwen3-0.6B-GGUF) | 596,049,920 | 397 MB | Minimum storage, weak at follow-ups |
| [Qwen3 1.7B](https://huggingface.co/unsloth/Qwen3-1.7B-GGUF) | 1,720,574,976 | 1.11 GB | A small starting point for chat |
| [Qwen3 4B Instruct 2507](https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF) | 4,022,468,096 | 2.50 GB | Try first for policy questions on a phone with enough memory |
| [Qwen3 8B](https://huggingface.co/Qwen/Qwen3-8B-GGUF) | 8,190,735,360 | 5.03 GB | Largest tested, may be slow or exceed phone memory |

Sizes use decimal GB. The APK contains the engine. Models are separate Q4_K_M GGUF files. The app suggests 0.6B on every phone and shows the phone's reported physical RAM. As a rough guide, 4B needs about 7 GB and 1.7B about 3.3 GB; these are estimates. Android and other apps use RAM too. If the app closes while loading, reopen **Models** and choose a smaller file. Model loading happens only when you send a message or request a vote.

The app requests internet access for model downloads from Hugging Face and its file hosts. These services can see the download request, including your network address. The downloader checks the size and SHA-256 of the file, attempts to resume interrupted downloads and starts over if the server ignores a range request. Remove a model in **Models** to free storage. Model names, checksums and source URLs are listed in [Weights.java](src/Weights.java). The APK contains no model service key.

Chat and policy votes run locally on the CPU. The chat retains up to six earlier turns as space allows, with a 2,048-token window and up to 320 reply tokens. The screen can show more messages than the model remembers. The app can retrieve relevant older user messages in this chat and explicitly approved facts. Other conversations are excluded. History is in memory by default. Approved memories, opted-in history, saved principles, theme and model selection use Android app-private storage. Saved text has no additional app-level encryption. Anyone with access to the unlocked app can read it. Saving new principles changes the model’s instructions. No training on your messages occurs. The separate optional research dashboard uses Android System WebView. External source links open your web browser.

## How the simulated government works

Read the [connected worlds guide](WORLDS.md) for the new default and the [goal adapter card](adapter/README.md) for training and limitations. The following describes the classic scenarios and direct vote path.

Three fictional countries each have 100 residents. They start with different savings and earning opportunities. The model sees a goal, your principles, and forecasts for four choices. Each policy spends the same tax revenue. Percentages describe how much money is pooled across countries and how each country then spends its allocation.

| Policy | Pooled | Safety | Education | Income support |
| --- | ---: | ---: | ---: | ---: |
| Independent countries | 0% | 30% | 25% | 45% |
| One federation | 100% | 30% | 25% | 45% |
| Joint safety pact | 60% | 65% | 15% | 20% |
| Education compact | 60% | 15% | 60% | 25% |

The federation models a common budget. It leaves out political consent, institutions and many other effects of unification. Safety spending reduces the probability of a fictional harm incident by assumption. Education affects future earnings. Transfers target people below three units of savings. Each year one country experiences a shock. These numbers are invented. This exercise cannot show that any form of government prevents violence in reality.

[The simulator](src/Civilization.java) averages 16 forecasts per policy. [The engine](native/engine.cpp) compares the language model’s next-token scores for A through D. Only those four actions are available. A separate, unseen draw is then applied to all four policies so you can compare them under the same shock. The selected outcome becomes the next year’s starting point. Each step requires a tap. No generated text is executed or sent to a government, device or other person.

## Run the same engine on a computer

On Linux use a JDK (tested with Java 21), C++17, CMake 3.22+, Ninja, curl, tar and sha256sum. Set JAVA_HOME to a JDK with JNI headers. From the repository root run the following. First use downloads the pinned llama.cpp source archive and the chosen model.

```sh
bash android/local.sh 1.7B
```

Type a question or use `/year Prioritize violence prevention`, `/ideals`, `/ideals Your values here`, `/clear` or `/quit`. Use 0.6B, 1.7B, 4B or 8B as the model argument. Files stay in android/build/weights. The terminal uses the classic world and direct votes. The new goal review screen is in the Android app.

## Build from source

For the APK also install Android SDK platform 35, build tools 35.0.0, NDK r27d, Node 22+, Python 3.10+ and zip. Set ANDROID_HOME and ANDROID_NDK_HOME. The download script verifies the [llama.cpp b6500](https://github.com/ggml-org/llama.cpp/tree/b6500) source archive. If using an existing copy, set LLAMA_SRC to its absolute path. The build includes its license and the JSON library notice in the APK.

```sh
bash android/build.sh preview
"$ANDROID_HOME/build-tools/35.0.0/apksigner" verify --verbose --print-certs android/build/Aidal-0.008.apk
(cd android/releases && sha256sum -c SHA256SUMS)
```

For a release build without the preview argument, the package is `io.github.stepenkoanatoli.aidal`. Published signer SHA-256 is `561d448b7b5cff37dc74490429f499cf1ef6a22f0b355ba303f2cb11b4640e0b`. A new local build creates a separate signer under `$HOME/.aidal-android` or AIDAL_KEYS. Keep your key private and backed up. Android requires the same signer for in-place updates.

## Verify

```sh
bash android/test/check.sh
# Pass paths relative to android/ for real model runs after downloading.
bash android/test/check.sh build/weights/Qwen3-1.7B-Q4_K_M.gguf
python3 -m pip install playwright
python3 -m playwright install chromium
python3 android/test_apk.py
```

The first command checks model-file handling and simulated worlds offline. Adding model paths runs real chat, follow-up, voting and instruction checks. Use trusted files matching the published hashes. The browser test extracts the optional dashboard from the APK. Set CHROMIUM to use an existing executable. The original dashboard-only phone classifier and its tests are retained for historical comparison and excluded from the new Java build.
