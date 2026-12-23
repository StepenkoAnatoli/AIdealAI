# Aidal 0.009

> This app runs no language model (owner's decision, 23 December 2026). Chat is off until the Aidal model, which is trained from scratch in `model/` ([POLICY.md](../POLICY.md)), is ready. The World, the knowledge library and the evidence lab work without one. Versions 0.001 to 0.008 ran Qwen3 weights through llama.cpp; their records are kept below.

Records of the Qwen3 versions: [Build and test 0.008](UPDATE8.md) · [Earlier preview](PREVIEW.md) · [Benchmark](COMPARISON.md)

## Previous stable release 0.002

[Download the Android app](https://github.com/StepenkoAnatoli/Aidal/raw/refs/heads/main/android/releases/Aidal-0.002.apk) · [Checksums](releases/SHA256SUMS) · [Test results](RESULTS.md)

## On your phone

> **Renamed (23 December 2026).** The app was AIdealAI; it is now **Aidal**, with the package id `io.github.stepenkoanatoli.aidal` and a new signing key (alias `aidal`). Phones treat it as a different app: uninstall the old AIdealAI app first if you no longer need its data. From 0.009 the app has no native library at all. The old signer in `$HOME/.aidealai-android` is no longer used; the first build makes a new one in `$HOME/.aidal-android`. Keep both folders private. The released 0.001 to 1.0.1 files were renamed `Aidal-*.apk`, but only the file names changed (`SHA256SUMS`): inside, each is still the old app, and installs as it always did:
>
> | File | Installs as | Package id | Signed with |
> | --- | --- | --- | --- |
> | `Aidal-0.001.apk`, `Aidal-0.002.apk`, `Aidal-1.0.0.apk`, `Aidal-1.0.1.apk` | AIdealAI | `io.github.stepenkoanatoli.aidealai` | the old key (SHA-256 `561D448B…`) |
>
> An app called Aidal, with the new package id and key, comes only from a build of this branch or later.

1. Build the APK (below) and open it on a device with Android 8 or newer. Tap **Install**. See [Android’s installation guide](https://support.google.com/android/answer/9457058) if prompted about the source. The published 0.002 APK (above) is the older Qwen3 app and runs on ARM64 only.
2. It installs as Aidal, separately from the old AIdealAI app, and starts with empty storage. Keep the old app if you need its data. Nothing is downloaded after install.
3. Open **World**. Tap **Compare five years**. In a connected world, type one English priority, tap **Read goal offline** and review the goal. Or tap **Choose a policy myself**.
4. Open **Knowledge library** or **Evidence lab** from the home screen.

**0.002** follows the first chat release, 0.001. The earlier 1.0.x numbers belonged to the dashboard prototype. Android uses a higher internal version code (4) and the same signing certificate for this upgrade. This release ships an arm64-v8a library. It cannot run on a 32-bit Android system or an Intel emulator.

## Explore the app

![Earlier native Android views (0.008, with Qwen3 chat) showing the chat home, a reply and a manually selected policy](preview.png)

- **Chat** is off until the Aidal model is ready. The home screen links to the World, the library and the evidence lab, and the clock reopens earlier chats. The moon switches themes.
- **History** keeps the 16 most recent chats and up to 48 exchanges in each, including chats saved by earlier versions. Use [Saved memories](MEMORY.md) for facts you approved. Tap **Save on this phone** to retain them between sessions. Turning it off removes the stored copy after confirmation. The trash icon removes one conversation. A saved conversation about a simulation includes that year's results.
- **World** starts in Generations with 300 people in 120 households. Choose one policy for 25 years and compare childhood poverty against three other paths. World also shows how the budget is split before you choose. After a decision, switch between poverty and harm counts. Each comparison uses the same events. Tap **View forecast and countries** to compare the selected forecast with its outcome. **Undo last year** replays earlier choices so you can try a different one. The world itself stays in memory for this session.

The app asks for no internet access and holds no model or service key. Approved memories, opted-in history and the theme use Android app-private storage. Saved text has no additional app-level encryption. Anyone with access to the unlocked app can read it. The separate optional research dashboard uses Android System WebView with network loads blocked. External source links open your web browser.

## How the simulated government works

Read the [connected worlds guide](WORLDS.md) for the new default. The [goal adapter card](adapter/README.md) records the Qwen3 goal adapter that versions 0.004 to 0.008 used. The following describes the classic scenarios.

Three fictional countries each have 100 residents. They start with different savings and earning opportunities. You see forecasts for four choices. Each policy spends the same tax revenue. Percentages describe how much money is pooled across countries and how each country then spends its allocation.

| Policy | Pooled | Safety | Education | Income support |
| --- | ---: | ---: | ---: | ---: |
| Independent countries | 0% | 30% | 25% | 45% |
| One federation | 100% | 30% | 25% | 45% |
| Joint safety pact | 60% | 65% | 15% | 20% |
| Education compact | 60% | 15% | 60% | 25% |

The federation models a common budget. It leaves out political consent, institutions and many other effects of unification. Safety spending reduces the probability of a fictional harm incident by assumption. Education affects future earnings. Transfers target people below three units of savings. Each year one country experiences a shock. These numbers are invented. This exercise cannot show that any form of government prevents violence in reality.

[The simulator](src/Civilization.java) averages 16 forecasts per policy. You choose one of the four actions; up to 0.008 a language model could choose instead. A separate, unseen draw is then applied to all four policies so you can compare them under the same shock. The selected outcome becomes the next year’s starting point. Each step requires a tap. No generated text is executed or sent to a government, device or other person.

## Build from source

Install Android SDK platform 35, build tools 35.0.0, a JDK (tested with Java 21), Node 22+, Python 3.10+ and zip, and set ANDROID_HOME. The NDK is no longer needed: the APK holds no native code.

```sh
bash android/build.sh preview
"$ANDROID_HOME/build-tools/35.0.0/apksigner" verify --verbose --print-certs android/build/Aidal-0.009.apk
(cd android/releases && sha256sum -c SHA256SUMS)
```

For a release build without the preview argument, the package is `io.github.stepenkoanatoli.aidal`. Published signer SHA-256 is `561d448b7b5cff37dc74490429f499cf1ef6a22f0b355ba303f2cb11b4640e0b`. A new local build creates a separate signer under `$HOME/.aidal-android` or AIDAL_KEYS. Keep your key private and backed up. Android requires the same signer for in-place updates.

## Verify

```sh
bash android/test/check.sh
bash android/test/tools.sh
TEST_JARS=/absolute/path ANDROID_HOME=/path/to/sdk bash android/test/android-check.sh
python3 -m pip install playwright
python3 -m playwright install chromium
APK=android/build/Aidal-0.009.apk python3 android/test_apk.py
```

The first command checks simulated worlds, the goal reader and the recorded results offline. The second checks the library, the signer, and that the app downloads, loads and names no external model. The third runs the app's screens on Android 13 and 15 with Robolectric: TEST_JARS is a folder with JUnit 4.13.2, Robolectric 4.14.1 and its dependencies, the classes of AndroidX monitor 1.7.2 and espresso idling resource 3.6.1, and the Android 13 and 15 instrumented jars (`android-all-instrumented` 13-robolectric-9030017-i7 and 15-robolectric-12650502-i7). The browser test extracts the optional dashboard from the APK. Set CHROMIUM to use an existing executable. The original dashboard-only phone classifier and its tests are retained for historical comparison and excluded from the new Java build.
