# Rust for the future business simulator (research, 2026-12-22)

Research only. Nothing has been ported to Rust, and nothing should be until the
JavaScript-versus-Rust comparison ([simulator-js-vs-rust-benchmark.md](simulator-js-vs-rust-benchmark.md))
has been run and the owner decides. The simulator's evaluation design is in PR #19
(`research/business-simulator-evaluation.md`). Facts below come from the sources at
the end, as read on 2026-12-22. Versions move, so re-check them before any build.

## Recommendation

1. **Keep the JavaScript engine as the reference.** The existing simulator is
   `simulate()` in `index.html`: two villages of 100 residents, 60 days, a 32-bit
   LCG and integer food accounting checked every day. Any Rust engine must
   reproduce its outputs bit for bit before its speed counts.
2. **Port only if the comparison shows a need.** Port if Rust is several times
   faster on the workloads that matter: many paired worlds for evaluation, and
   long runs on a phone. The core would be a small, pure `no I/O` crate. Bindings
   are added per target: native CLI, Android, the browser and Python.
3. **Parallelise across worlds, not inside a world.** Evaluation runs many
   independent worlds (seeds × policies × scenarios). Running each world
   sequentially and collecting results in index order is deterministic by
   construction, and it scales with cores.
4. **Browser: single-threaded WebAssembly first.** Threads in WebAssembly still
   need a nightly toolchain and cross-origin isolation (below). Parallelism in
   the browser can come from one Web Worker per batch of worlds.
5. **Android: a JNI library built with cargo-ndk.** The repository already ships
   a native library with 16 KB page alignment and could add a Rust one beside it.
   Kotlin bindings could come later through UniFFI (MPL-2.0).
6. **Python: PyO3 + maturin**, so `model/` (training data, evaluation) can call
   the same engine the app uses.

## Rayon and deterministic parallel simulation

- **Rayon 1.12.0** (released 2026-04-14): dual-licensed MIT and Apache-2.0.
  Its published manifest requires rustc 1.80 or newer (crates.io
  `rust_version`); the 1.85 in the repository's main branch is not released
  yet. Parallel iterators produce "the same results as their sequential
  counterparts" for the most part, but side effects "may occur in a different
  order".
- **Reductions:** a bare parallel `sum::<f64>()` or `fold().reduce()` groups
  partial sums by work-stealing, so a floating-point result can vary from run
  to run. The fix is to fold fixed blocks with `par_chunks(...).collect()`,
  which is indexed and keeps block order, then merge the blocks sequentially
  (rustyml documents this pattern).
- **Rules for a deterministic engine** (these apply in any language, and the
  JavaScript engine follows most of them already):
  - **One RNG stream per world, seeded from (base seed, world index)**, never a
    shared generator: the result must not depend on which thread runs which
    world.
  - **Integer state for money and goods.** Shekels in agorot (cents) as `i64`,
    and goods as counts. Integer sums are exact and associative, so any
    reduction order gives the same total.
  - **No iteration over hash maps in simulation logic.** Rust's default
    `HashMap` is randomly seeded and iterates "in arbitrary order", which
    differs between runs. Use `Vec`, `BTreeMap` or `IndexMap`.
  - **Stable sorts with a total order.** JavaScript's `Array.prototype.sort` has
    been stable since ES2019; Rust's `sort_by` is stable. Break ties by id, and
    never compare NaN.
  - **A state hash every tick** (for example FNV-1a over a canonical byte
    encoding), compared across runs, thread counts and platforms in CI.
- **RNG portability:** the rust-random project makes only limited
  reproducibility promises. Value-breaking changes are allowed in minor
  versions. ChaCha8Rng is its recommended portable generator, `SmallRng` and
  `StdRng` are not, and `usize` should never be sampled directly when
  portability matters. For parity with the JavaScript engine, the simplest
  choice is to copy the engine's own LCG in a few lines of Rust (wrapping `u32`
  arithmetic) rather than depend on a crate. Pin any RNG crate version that is
  used.

## WebAssembly

- **The target:** `wasm32-unknown-unknown` is a Tier 2 target ("guaranteed to
  build").
- **wasm-bindgen 0.2.130** (Apache-2.0 or MIT) generates the JavaScript glue.
- **Threads:** wasm-bindgen-rayon 1.3.0 (Apache-2.0, released 2024-12-21)
  brings Rayon to the web. It needs:
  - a nightly compiler and `-Z build-std=panic_abort,std`;
  - `-C target-feature=+atomics,+bulk-memory`;
  - the `web` target;
  - a cross-origin isolated page (`Cross-Origin-Opener-Policy: same-origin`,
    `Cross-Origin-Embedder-Policy: require-corp`), because it relies on
    `SharedArrayBuffer`.

  Browsers without threads need a second, single-threaded build. That is too
  much machinery for v1, which is why the recommendation is single-threaded
  WebAssembly.
- **Determinism:** the WebAssembly specification admits only "limited, local"
  nondeterminism. That covers the bit pattern of NaN results and the relaxed
  SIMD proposal, which gave up cross-architecture determinism. With integer
  state, no NaNs, and no relaxed SIMD, outputs can match native Rust and
  JavaScript exactly.

## Android

- **The targets:** `aarch64-linux-android`, `armv7-linux-androideabi` and
  `x86_64-linux-android` are Tier 2 without host tools.
- **Build and bindings:**
  - **cargo-ndk** 4.1.2 (Apache-2.0 or MIT) builds Rust for those targets with
    the installed NDK.
  - **The `jni` crate** 0.22.5 (Apache-2.0 or MIT) implements native Java
    methods in Rust.
  - **UniFFI** 0.33.0, Mozilla's bindings generator (MPL-2.0), generates Kotlin,
    Swift, Python and Ruby bindings. It is used in Firefox for Android.
- **16 KB pages:** from 1 November 2025, new apps and updates on Google Play
  that target Android 15+ must support 16 KB memory pages on 64-bit devices.
  The current Android page also says that from 1 February 2027, updates
  without 16 KB support cannot be released.
  - This repository already complies for its native library:
    `android/native/build.sh` builds with
    `ANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON` (it asks for NDK r27d in its error
    message but does not check the version), `CMakeLists.txt` links with
    `-Wl,-z,max-page-size=16384`, and `android/RESULTS.md` records the checked
    alignment.
  - A Rust library would need the same link flag. That is an inference from the
    CMake build, not yet tested. It should be verified the same way, with the
    APK Analyzer or `check_elf_alignment.sh`.

## Python (PyO3)

- **PyO3 0.30.1** (Apache-2.0 or MIT, released 2026-10-14) needs Rust 1.85+ and
  CPython 3.9+. **maturin 1.16.0** (Apache-2.0 or MIT) builds and publishes the
  wheels.
- **Stable-ABI wheels:**
  - `abi3` builds one wheel for many Python versions, but the free-threaded
    build cannot load it.
  - `abi3t`, from Python 3.15 (PEP 803), serves both builds.
  - Since PyO3 0.28, modules are assumed thread-safe by default.
- **For Aidal:** an `abi3` wheel for the minimum Python version is enough;
  `model/` runs on 3.11–3.13.

## Commercial licensing

- **Rust itself:** official Rust projects are generally dual-licensed under
  Apache-2.0 and MIT.
- **Every crate above is permissive:**
  - Apache-2.0 or MIT: Rayon, wasm-bindgen, jni, cargo-ndk, PyO3, maturin,
    rand_chacha 0.10.1, cargo-deny.
  - Apache-2.0 only: wasm-bindgen-rayon. It is fine commercially, but a
    redistribution must keep its notices.
- **UniFFI is MPL-2.0.** That is file-level copyleft: modified MPL files must be
  published, while the rest of the application stays closed. It is acceptable,
  but its licence text must ship with the app. `android/build.sh` already copies
  `llama-license.txt` and `json-license.txt` into the APK's assets, and
  `android/test_apk.py` checks the llama one is there. UniFFI's MPL-2.0 text
  and the Rust crates' MIT and Apache-2.0 notices would go the same way.
- **Enforcement:** add `cargo-deny` (Apache-2.0 or MIT) in CI. Its licences
  check verifies "that every crate you use has license terms you find
  acceptable". Allow Apache-2.0, MIT, BSD-2/3, ISC, Zlib and Unicode-3.0. Allow
  MPL-2.0 only for UniFFI and its crates, and deny everything else, so a new
  dependency cannot bring in a copyleft or non-commercial licence unnoticed.

## Open questions for the owner

- **Targets that matter first:** phone, browser, desktop or server evaluation.
  This decides which workloads in the benchmark proposal carry the decision.
- **Shipping or tooling:** whether Rust should ship in the app, or stay in
  evaluation tooling (Python/CLI) first.

## Sources

- **Rayon:**
  - [Rayon README](https://github.com/rayon-rs/rayon)
  - [rayon 1.12.0 docs](https://docs.rs/rayon/latest/rayon/)
  - [rayon 1.12.0 on crates.io](https://crates.io/crates/rayon/1.12.0) (`rust_version` 1.80, released 2026-04-14)
  - [rustyml: deterministic reductions with Rayon](https://docs.rs/crate/rustyml/0.14.0/source/guide/en/src/Chapter-06/6.3._Parallel_Reductions.md)
- **Rust and JavaScript behaviour:**
  - [Rust `HashMap` docs](https://doc.rust-lang.org/std/collections/struct.HashMap.html)
  - [MDN `Array.prototype.sort`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/sort)
  - [Rust Rand Book: reproducibility](https://rust-random.github.io/book/crate-reprod.html)
  - [Rust Rand Book](https://rust-random.github.io/book/print.html)
  - [rand_chacha](https://docs.rs/crate/rand_chacha/latest)
- **Rust targets and licences:**
  - [Rust platform support](https://doc.rust-lang.org/rustc/platform-support.html)
  - [Rust licences](https://www.rust-lang.org/policies/licenses)
  - [cargo-deny](https://docs.rs/crate/cargo-deny/latest)
- **WebAssembly:**
  - [wasm-bindgen](https://docs.rs/crate/wasm-bindgen/latest)
  - [wasm-bindgen-rayon](https://docs.rs/crate/wasm-bindgen-rayon/latest)
  - [web-thread (COOP/COEP headers)](https://docs.rs/web-thread/0.2.0/src/web_thread/lib.rs.html)
  - [WebAssembly nondeterminism](https://www.webassembly.org/docs/nondeterminism/)
  - [Wasmtime: deterministic execution](https://docs.wasmtime.dev/examples-deterministic-wasm-execution.html)
- **Android:**
  - [Android: 16 KB page sizes](https://developer.android.com/guide/practices/page-sizes?hl=en)
  - [Android Developers Blog, May 2025](https://android-developers.googleblog.com/2025/05/prepare-play-apps-for-devices-with-16kb-page-size.html?hl=es_CL)
  - [cargo-ndk](https://docs.rs/crate/cargo-ndk/latest)
  - [jni](https://docs.rs/crate/jni/latest)
  - [UniFFI](https://docs.rs/crate/uniffi/latest)
  - [UniFFI repository metadata (MPL-2.0)](https://awesome.ecosyste.ms/projects/github.com%2Fmozilla%2Funiffi-rs)
  - [UniFFI in Firefox](https://android.googlesource.com/platform/external/rust/crates/uniffi_core/)
- **Python:**
  - [PyO3](https://docs.rs/crate/pyo3/latest)
  - [PyO3 free-threading guide](https://docs.rs/crate/pyo3/0.29.1/source/guide/src/free-threading.md)
  - [PyO3 features: abi3/abi3t](https://docs.rs/crate/pyo3/0.29.0/source/guide/src/features.md)
  - [PEP 803](https://peps.python.org/803)
  - [maturin](https://docs.rs/crate/maturin/latest)
