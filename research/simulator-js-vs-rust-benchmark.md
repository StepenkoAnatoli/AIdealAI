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
| **Rust optimised** | The port with the same changes as JS optimised (flat arrays, no per-day allocation) and nothing else, so each language gets one optimised variant |
| **Rust + Rayon** | The port, with worlds run in parallel (`into_par_iter().map(world).collect()`) |
| **Rust → wasm** | The port built for `wasm32-unknown-unknown` with wasm-bindgen, single-threaded, run in Chromium and Node |

**The port must keep the reference's arithmetic exactly:**

- `u32` wrapping multiply and add for the LCG, then `x as f64 / 4294967296.0`.
- f64 for `yieldChance = 0.35 + 0.45·draw` and the drought factor, with no fused
  multiply-add (Rust does not contract by default).
- For each resident in order, draw the starting stock first, then the yield
  chance: `(draw·3.0).floor()` for the 100 valley residents and
  `(draw·9.0).floor()` for the 100 hill residents.
- A stable `sort_by` on `order` (JavaScript's sort has been stable since ES2019).
- `i64::MAX` for the unlimited budget, and the same pop-from-end order.

## Equivalence gate (before any timing counts)

1. **World order.** Worlds are enumerated with the seed outermost, then rule,
   drought and loss, each in the order listed in the workload table. In W2,
   world `i` is seed `⌊i / 72⌋ + 1`, rule `⌊i / 9⌋ mod 8`, drought index
   `⌊i / 3⌋ mod 3`, loss index `i mod 3`. So "the first tenth of W2" is seeds
   1–1,000 with all 72 parameter combinations (72,000 worlds), and parallel
   runs split by contiguous seed ranges and write results back in this order.
2. **One canonical line per world**, ASCII, ending in `\n`:
   `seed,rule,drought,loss;d1 d2 … dD;valley hill;total`. Drought and loss are
   written as the literal strings from `bench/workloads.json` (`0`, `0.5`,
   `0.9`, `0.1`, `0.3`), and every other field is a base-10 integer. For
   example, seed 17 with rule 7, drought 0.5 and loss 0.1 gives this line in
   the reference:

   ```text
   17,7,0.5,0.1;0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 3 7 3 8 6 2 7 5 4 11 1 6 5 1 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0;70 0;70
   ```
3. **Digests:** SHA-256 over the lines of a workload in world order, plus one
   SHA-256 per block of 1,000 worlds. A mismatch is narrowed to its first
   differing block, whose lines the run then writes out for a diff.
4. **Every implementation, thread count and platform must produce the same
   digest as the JS reference.** One mismatch voids that implementation's
   timings until it is fixed.
5. **The scaled workload (W3) has its own reference.** It needs a
   parameterised engine, defined next. The parameterised JavaScript engine
   must first reproduce the reference digest on all of W2 at the default
   parameters. Its W3 digest then becomes the W3 reference, which every other
   implementation must match.

**Parameterised engine.** These are the constants `simulate()` hard-codes and
how each one scales. The defaults reproduce `index.html` exactly.

| Constant in `index.html` | Parameter | Default | W3 value |
| --- | --- | --- | --- |
| 100 residents per village (`i<100`, `length:200`) | `n` per village | 100 | 1,000 or 10,000 |
| Starting stock ×3 (valley) and ×9 (hill) | unchanged | 3, 9 | 3, 9 |
| 60 days (`day<=60`) | `D` days | 60 | 365 |
| Drought on days 21–40 | days `⌊D/3⌋+1` to `⌊2D/3⌋` | 21–40 | 122–243 |
| Rule 7 buffer `−26`, applied while `day<60` | buffer `B`, applied while `day<D` | 26 | `26·n/100`: 260 or 2,600 |
| `+200` in the daily accounting check | `+2n` (every resident) | 200 | 2,000 or 20,000 |

The rule 7 buffer of 26 was tuned on 200 residents and 60 days (a comment in
`index.html` says so). Scaling it with `n` keeps the workload comparable, not
tuned; W3 measures speed, not policy quality.

## Workloads

| ID | Workload | Worlds | Measures |
| --- | --- | ---: | --- |
| W1 | One world: seed 1–10,000 in turn, drought 0.5, loss 0.1, rule 7 | 10,000 | Latency per world (median, p95), after in-process warm-up |
| W2 | Evaluation sweep: seeds 1–10,000 × rules 0–7 × drought {0, 0.5, 0.9} × loss {0, 0.1, 0.3}, one thread | 720,000 | Worlds per second, peak memory |
| W3 | Scale: 2,000 and 20,000 residents, 365 days, seeds 1–100, rule 7, drought 0.5, loss 0.1, with the parameters below | 100 each | Seconds per world-year; shows the per-tick and sorting cost |
| W4 | W2 in parallel: Rust + Rayon, and JS with `worker_threads` over seed ranges, for 1, 2, 4 and 8 workers | 720,000 for the digest; the first tenth is timed | Throughput and scaling efficiency; the digest must equal W2's |
| W5 | Browser: W1 and the first tenth of W2 (seeds 1–1,000), JS in the page versus Rust → wasm (single-threaded), headless Chromium | 10,000 / 72,000 | Same as W1/W2 plus module start-up time |
| W6 | Android phone (arm64): W1, the first tenth of W2, and W3 at 2,000 residents. Rust through JNI, versus JS in the app's WebView (or QuickJS, if that is what the app would ship) | 10,000 / 72,000 / 100 | Latency, throughput, seconds per 2,000-resident year, energy if the device reports it |

**How long the JavaScript side takes.** The JS reference took 2.3 to 2.6 ms
per world in three runs of 4,000 worlds each, after 500 worlds of warm-up.
The worlds alternated rules 0 and 7, with drought 0.5 and loss 0.1. The runs
used Node 22.24 on this workspace's 2 cores, with other jobs running
(2026-12-22, `simulate()` copied from `index.html`). At that rate, one full W2
pass would take about 28 to 31 minutes single-threaded (an estimate). So the
timing protocol below times the first tenth of W2 and checks the full W2
digest once.

## How to measure

- **Machines:**
  - W1–W4 on one Linux machine with at least 8 cores. This workspace has 2, so
    it can run W1–W3 but not the scaling in W4.
  - W5 on the same machine in Chromium.
  - W6 on one named phone.
  - Record the CPU, memory, OS, Node, Rust and Chromium versions in the
    results file.
- **Timing:**
  - **Full W2 and W4, once per implementation and worker count:** for the
    digest, the total time and peak memory. They are not repeated.
  - **Timed runs:** 20 runs of each workload below (10 for W3), with the
    implementations in random order each time. The interval below resamples
    whole runs, and five runs are too few for it to mean much. Each run is a fresh process,
    because `hyperfine --warmup` repeats whole processes and does not warm a
    JIT inside one. Start-up and untimed warm-up are reported separately.
    - **W2 (first tenth) and W4 (first tenth, at each worker count):** the
      process first simulates 1,000 worlds without timing, then times every
      block of 1,000 worlds with an in-process clock.
    - **W1:** the process first simulates 1,000 worlds without timing, then
      times each of the 10,000 worlds on its own, for the per-world median and
      p95.
    - **W3:** the process first simulates one world of the same size without
      timing, then times each of the 100 worlds on its own. A verification run
      of a JavaScript engine built from the table above took 0.31 s for one
      2,000-resident year and 4.2 s for one 20,000-resident year (Node 22, this
      workspace). That engine is not in the repository, so these figures only
      size the run time and are not results. At that speed, ten JavaScript runs
      at 20,000 residents take about 70 minutes.
  - **What the clock covers:** simulating the block's worlds and building
    their canonical lines in memory. Hashing the lines (SHA-256) and writing
    them are outside the clock, timed separately and reported beside it, since
    string and hash work costs the two languages differently. In parallel runs
    the clock also covers handing worlds to the workers and collecting the
    results back in order (`worker_threads` messages, Rayon's collect),
    because that is part of what a user waits for.
  - **Peak RSS** comes from `/usr/bin/time -v`.
  - **Reporting:** the median and interquartile range of the block times, and
    the JS/Rust ratio with a bootstrap 95% confidence interval. The interval
    resamples whole runs, then blocks or worlds within them.
- **Builds:**
  - The main rows use portable builds (no `-C target-cpu=native`); a native
    build is one extra row.
  - The JS rows are measured once warmed up, plus one cold run.
- **Raw data:** every run writes `bench/results/<machine>-<date>.json` with all
  timings and the digests. The README table is generated from those files only.

## Decision rule (proposed; the owner sets the thresholds before anything is run)

Port the simulator core to Rust only if all of these hold:

1. All implementations pass the equivalence gate.
2. On the owner's priority targets, Rust beats JavaScript by at least the
   threshold. Here the threshold is met only if the lower bound of the 95%
   confidence interval of the JS/Rust time ratio reaches it, not the point
   estimate:
   - 3× single-threaded on the first tenth of W2, comparing the better of the
     two JS variants with the better of the two single-threaded Rust variants;
   - or 3× throughput at 8 workers on W4, against the `worker_threads` row,
     which uses whichever JS variant was faster on W2;
   - or enough on W6 to meet an interactive target, for example one 2,000-
     resident year (the W3 parameters) in under 100 ms on the phone.
3. Its build and licence cost is acceptable (see simulator-rust.md: the
   nightly toolchain for wasm threads, the 16 KB page flag on Android, shipping UniFFI's MPL-2.0
   text with the APK's other licence files).

Otherwise keep the optimised JavaScript and re-run the comparison when the
simulator grows (more agents, longer horizons). A null result is a valid outcome.

## What building it would involve (after approval)

| Step | Files |
| --- | --- |
| Extract the reference and its digest | `bench/js/reference.mjs` (copied from `index.html`, unchanged), `bench/js/digest.mjs`, a test that the copy matches `index.html` |
| Parameterised JS engine and JS optimised | `bench/js/engine.mjs`, `bench/js/optimised.mjs`, checked against the reference digest on W2; `engine.mjs` then fixes the W3 reference digest |
| Rust port and Rust optimised | `bench/rust/` (one crate, no dependencies except Rayon and wasm-bindgen behind features; the optimised port behind its own binary), both checked against the same digest |
| Workload runner | `bench/workloads.json`, `bench/run.sh`, `bench/js/run.mjs`, `bench/rust/src/bin/run.rs` |
| Results | `bench/results/*.json`, a generated table in `bench/README.md` |

**Risks:**
- A porting slip, caught by the digest.
- JIT warm-up and garbage collection on the JS side, handled by warm-up runs
  and reporting cold runs separately.
- Measuring only the machine at hand. W6 needs a real phone, and W4 needs at
  least 8 cores.
