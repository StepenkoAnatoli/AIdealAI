# AIdealAI for Android

[Download AIdealAI 1.0.1](https://github.com/StepenkoAnatoli/AIdealAI/raw/refs/heads/main/android/releases/AIdealAI-1.0.1.apk) · [SHA-256 checksum](releases/SHA256SUMS)

Open the downloaded APK on Android and tap **Install**. If prompted, allow installation from the app you used to open the file. You can revoke that permission afterwards. See [Android’s instructions](https://support.google.com/android/answer/9457058).

The app requires Android 8.0 or later and targets Android 15. The first screen runs the trained question classifier directly on Android. The optional dashboard uses Android System WebView. If it fails to open, update WebView and try again. You can keep asking questions on the first screen. It has no native CPU-specific libraries and requests no Android permissions. Its models and data are bundled. Tapping a reference link opens your browser.

## Try it

Type “How many false alarms in 2022?” or tap a suggested question. Quick answers use the 20% reserve method, a 20% review budget and a rise of at least one percentage point. Tap **Open dashboard** for the full experiment.

- **Ask** accepts the same short English questions. Expand the line below the question to change the comparison.
- **Hunger** compares warning methods with the same review capacity. It includes historical tests for vaccination, drinking water and electricity.
- **Explore** shows public indicators for 217 economies.
- **Villages** simulates food sharing under drought. Change harvest or transport losses to try a new forecast. Tap a question below the results for a comparison.

The question classifier selects a topic and the saved report supplies the numbers. It can misunderstand a question. The separate desktop Ollama conversation needs a server and is omitted. This app cannot make live predictions or decide who needs help.

## Build and verify

Use Bash, JDK 17 or 21, Node.js 18+, Python 3.10+, zip, sha256sum and the Android SDK with platform 35 and build tools 35.0.0. Set `ANDROID_HOME` to the SDK directory and run from the repository root.

```sh
node android/test_questions.cjs
bash android/build.sh
"$ANDROID_HOME/build-tools/35.0.0/apksigner" verify --verbose --print-certs android/build/AIdealAI-1.0.1.apk
(cd android/releases && sha256sum -c SHA256SUMS)
```

The package is `io.github.stepenkoanatoli.aidealai`. The published signer’s SHA-256 fingerprint is `561d448b7b5cff37dc74490429f499cf1ef6a22f0b355ba303f2cb11b4640e0b`. The public repository contains no private key. The build creates a unique local key on first use in `$HOME/.aidealai-android` or the directory named by `AIDEAL_KEYS`. Keep that directory private and back it up. Android requires the same signer for in-place updates. A personal build signed with a different key requires uninstalling the previous copy first.

The build generates Java constants from the learned weights and the dashboard’s answer functions. The native test compares the Android classifier and its answers with the original JavaScript. The app also packages the checked-in dashboard and village simulation. The optional browser test extracts the HTML directly from the signed APK, compares it to the source, and exercises the mobile controls offline.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 android/test_apk.py
```

To use an existing Chromium executable, set `CHROMIUM` to its path. Set `APK` to test a different file, such as the published APK. Data attribution and methods are in [World indicators](../world/README.md) and [Review gaps](../world/REACH.md).
