# Proposal: JavaScript versus Rust simulator performance, identical workloads (2026-12-22)

A proposal only: no Rust code exists and nothing has been measured. It says what to
build, what to run and how to decide, so the result can settle whether the business
simulator moves to Rust ([simulator-rust.md](simulator-rust.md)).

## What is compared

The reference is the existing engine, `simulate(seed, drought, loss, rule)` in
`index.html`. Each world has two villages of 100 residents and runs for 60 days.
The engine draws from a 32-bit LCG, `x = 1664525·x + 1013904223 mod 2³²`, divided
by 2³². Each resident draws a fixed number of values per day. Food is shared by
stable sorts and stack pops, and every day an integer accounting check throws if
food was created or lost.

| Implementation | What it is |
| --- | --- |
| **JS reference** | `simulate()` extracted unchanged into an ES module, run on Node 24 (the version CI uses) |
| **JS optimised** | The same logic with typed arrays and no per-day allocation. It separates language speed from algorithm cost |
| **Rust port** | A line-by-line port of the reference, a release build with `lto = "fat"`, `codegen-units = 1`, `panic = "abort"` and a pinned toolchain |
| **Rust + Rayon** | The port, with worlds run in parallel (`into_par_iter().map(world).collect()`) |
| **Rust → wasm** | The port built for `wasm32-unknown-unknown` with wasm-bindgen, single-threaded, run in Chromium and Node |

**The port must keep the reference's arithmetic exactly:**

- `u32` wrapping multiply and add for the LCG, then `x as f64 / 4294967296.0`.
- f64 for `yieldChance = 0.35 + 0.45·draw` and the drought factor, with no fused
  multiply-add (Rust does not contract by default).
- `(draw·3.0).floor()` for the starting stock.
- A stable `sort_by` on `order` (JavaScript's sort has been stable since ES2019).
- `i64::MAX` for the unlimited budget, and the same pop-from-end order.

## Equivalence gate (before any timing counts)

1. **One canonical output per world:**
   - the inputs (seed, rule, drought and loss as given);
   - the 60 daily miss counts;
   - the missed meals per village;
   - the total.
2. **One digest per workload:** SHA-256 over all world outputs in index order.
3. **Every implementation, thread count and platform must produce the same
   digest as the JS reference.** One mismatch voids that implementation's
   timings until it is fixed. Each run also writes the first 5 world outputs,
   so a mismatch can be located.
4. **The scaled workloads (W3)** use a parameterised version of the engine.
   That version must first reproduce the reference digest at the default
   parameters (200 residents, 60 days).

## Workloads

| ID | Workload | Worlds | Measures |
| --- | --- | ---: | --- |
| W1 | One world: seed 1–10,000 in turn, drought 0.5, loss 0.1, rule 7 | 10,000 | Latency per world (median, p95), after in-process warm-up |
| W2 | Evaluation sweep: seeds 1–10,000 × rules 0–7 × drought {0, 0.5, 0.9} × loss {0, 0.1, 0.3}, one thread | 720,000 | Worlds per second, peak memory |
| W3 | Scale: 2,000 and 20,000 residents, 365 days, seeds 1–100, rule 7 | 100 each | Seconds per world-year; shows the per-tick and sorting cost |
| W4 | W2 in parallel: Rust + Rayon, and JS with `worker_threads` over seed ranges, for 1, 2, 4 and 8 workers | 720,000 | Throughput and scaling efficiency; the digest must equal W2's |
| W5 | Browser: W1 and the first tenth of W2, JS in the page versus Rust → wasm (single-threaded), headless Chromium | 10,000 / 72,000 | Same as W1/W2 plus module start-up time |
| W6 | Android phone (arm64): W1 and the first tenth of W2. Rust through JNI, versus JS in the app's WebView (or QuickJS, if that is what the app would ship) | 10,000 / 72,000 | Latency, throughput, energy if the device reports it |

## How to measure

- **Machines:**
  - W1–W4 on one Linux machine with at least 8 cores. This workspace has 2, so
    it can run W1–W3 but not the scaling in W4.
  - W5 on the same machine in Chromium.
  - W6 on one named phone.
  - Record the CPU, memory, OS, Node, Rust and Chromium versions in the
    results file.
- **Timing:**
  - Process-level with `hyperfine --warmup 3 --runs 15`, randomising the order
    of implementations.
  - In-process timers for W1 and W5, to exclude start-up, with start-up
    reported separately.
  - Peak RSS from `/usr/bin/time -v`.
  - Report the median and interquartile range, and the JS/Rust ratio with a
    bootstrap 95% confidence interval.
- **Builds:**
  - The main rows use portable builds (no `-C target-cpu=native`); a native
    build is one extra row.
  - The JS rows are measured once warmed up, plus one cold run.
- **Raw data:** every run writes `bench/results/<machine>-<date>.json` with all
  timings and the digests. The README table is generated from those files only.

## Decision rule (proposed; the owner sets the thresholds before anything is run)

Port the simulator core to Rust only if all of these hold:

1. All implementations pass the equivalence gate.
2. On the owner's priority targets, Rust beats the **better** of the two JS
   variants by at least:
   - 3× single-threaded on W2, or
   - 3× throughput at 8 workers on W4, or
   - enough on W6 to meet an interactive target, for example one 2,000-resident
     year in under 100 ms on the phone.
3. Its build and licence cost is acceptable (see simulator-rust.md: the
   nightly toolchain for wasm threads, the 16 KB page flag on Android, the
   MPL-2.0 note for UniFFI).

Otherwise keep the optimised JavaScript and re-run the comparison when the
simulator grows (more agents, longer horizons). A null result is a valid outcome.

## What building it would involve (after approval)

| Step | Files |
| --- | --- |
| Extract the reference and its digest | `bench/js/reference.mjs` (copied from `index.html`, unchanged), `bench/js/digest.mjs`, a test that the copy matches `index.html` |
| Parameterised JS engine and JS optimised | `bench/js/engine.mjs`, `bench/js/optimised.mjs`, checked against the reference digest |
| Rust port | `bench/rust/` (one crate, no dependencies except Rayon and wasm-bindgen behind features), checked against the same digest |
| Workload runner | `bench/workloads.json`, `bench/run.sh`, `bench/js/run.mjs`, `bench/rust/src/bin/run.rs` |
| Results | `bench/results/*.json`, a generated table in `bench/README.md` |

**Risks:**
- A porting slip, caught by the digest.
- JIT warm-up and garbage collection on the JS side, handled by warm-up runs
  and reporting cold runs separately.
- Measuring only the machine at hand. W6 needs a real phone, and W4 needs at
  least 8 cores.
