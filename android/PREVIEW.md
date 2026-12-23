# Android 0.007 preview

> **Record of the Qwen3 versions.** Qwen, llama.cpp and the model code were removed from the app in 0.009 (owner's decision, 23 December 2026). Files this page names, such as `android/native/`, the weight and adapter classes and their tests, are in commit 4aa224f and earlier; commands that need them no longer run on a later checkout.

Install the supplied APK as a new app. Its package is `io.github.stepenkoanatoli.aidal.v7`, version code 10. It uses a new local preview key. Older apps have separate storage, and the preview cannot import their models or chats. Do not remove an earlier installation to try this build.

The APK contains ARM64, ARMv7 and x86-64 libraries. Android 8 or later is required. Only Qwen3 0.6B is offered for download by the 32-bit process. Chat speed and memory requirements vary by device. Open **Knowledge library** or **World** to try the app without downloading a model.

## Installation checks

The supplied file has 9,319,431 bytes. Its SHA-256 digest is `bda20bdee3b5ce51eeb81d7235dc08d3ec1e6f509bb1a95cffbdcdd6323d4bbb`. Its signing certificate SHA-256 is `5800d84bf20a726b3f0880ebbe77dd3186fe6f5e1b2e2bb44b4360be0377d3f3`. A rebuild with a different key has different digests.

SDK signature checks succeeded for API 26, 28, 33, 35 and 36. API 26 warned that it did not recognize the later v3 signature scheme. The ZIP check passed, and all three libraries have 16 KB ELF load alignment. The old 0.006 file matched its original checksum and verified successfully, but provided only an arm64-v8a library. The archived 0.005 and 0.006 packages shared the same signing certificate and package name.

On the same Android 13 AOSP x86-64 emulator, 0.006 failed with `INSTALL_FAILED_NO_MATCHING_ABIS` and the signed 0.007 preview installed successfully. The initial launch command exceeded its wait time. The home screen rendered behind a System UI timeout dialog. Several Android services stalled on this software-only emulator. Treat this as an install and initial render check. It does not establish normal phone performance. Android's generic installation error cannot identify the cause on an individual phone.

For a more specific installation result on your own trusted Android test device, run `adb install -r Aidal-0.007.apk` with Android platform tools. Record the exact INSTALL_FAILED code. Do not disable device protections. A phone must have room for the app, working storage and any model downloaded later.

Set `APK` to the absolute APK path when running `bash android/test/tools.sh` to include the package checks. A separate host check opened the actual APK lesson asset with a 32 MB Java heap. It found 173 of the 188 exact lesson titles first and all 188 in the top ten. This title check is easier than the question set below. A randomized check of 10,000 integer budget comparisons passed.

## Test and reproduce

Use the [build instructions](README.md). The preview build uses Node to generate the search index from the bundled lessons, and compiles the three native targets. The emulator-only variant uses x86-64. Keep the local signing key outside the repository.

- Run `bash android/test/check.sh` for the reproducible simulation, trained weight and reference score checks.
- Run `node knowledge/tool.cjs check`, `node --test knowledge/knowledge.test.cjs search/search.test.cjs` and `bash android/test/tools.sh` to validate the corpus, calculations and phone search. On the 80 existing English questions the phone index found a matching lesson first 59 times and in its first three 73 times. The Hebrew query tests check topic aliases. The 188 lessons are in English.
- Run `bash android/native/build.sh host` and `bash android/test/android-check.sh` for the host Android 13 tests. Set WEIGHTS to the absolute folder containing Qwen3-0.6B-Q4_K_M.gguf and TEST_JARS to a folder with JUnit 4.13.2, Robolectric 4.14.1, transitive dependencies, extracted AndroidX monitor and espresso idling resource classes and Android 13 and 15 instrumented jars. The library UI test injects the compiled index. The APK dashboard test reads the actual archive.
- Run `python android/test_apk.py` with Playwright and a working Chromium executable in CHROMIUM. The embedded dashboard is exercised at 320×640, 360×740, 412×915 and 740×360.
- A separate device suite is available with `maestro test android/test/flows`. No physical phone or Maestro result is claimed here.
