# Business simulator: implementation plan (2026-12-22)

A plan only. No simulator code, no Rust code and no port exist yet, and nothing
here starts until the owner approves it. It turns the earlier proposal (a
"decision lab" for one trade, with the full digital twin as the destination)
into an order of work. That proposal was a document written in a Claude
chat, "Aidal Business Simulator: research and proposal"; it is not in this
repository, and this plan restates what it needs from it. It also includes a Rust prototype and a
deterministic JavaScript-versus-Rust performance comparison.

Related documents:
- [simulator-rust.md](simulator-rust.md): Rust, Rayon, WebAssembly, Android,
  PyO3 and licences.
- [simulator-js-vs-rust-benchmark.md](simulator-js-vs-rust-benchmark.md): the
  comparison protocol, on the existing `simulate()`.
- PR #19's `research/business-simulator-evaluation.md`: how the simulator will
  measure Aidal's decisions.

## Decisions this plan assumes (owner to confirm)

1. **Option B:** a decision lab for one trade first, not a full digital twin.
2. **The first trade is repair shops** (bookings, mechanics, parts, payments),
   unless the owner knows five owners in another trade.
3. **JavaScript is the reference engine.** Rust is a measured option: it
   replaces nothing until it reproduces the JavaScript outputs bit for bit and
   the decision rule says it is worth it.
4. **Invented shops only** until real shops consent; no customer data in this
   phase.

## Architecture

```mermaid
flowchart LR
  T[Trade file<br/>JSON, no code] --> E[Engine core<br/>pure, deterministic, versioned]
  S[Scenario + seed] --> E
  P[Plans and baselines<br/>change nothing, simple rules, Aidal] --> E
  E --> L[Event log<br/>every booking, payment, stock move]
  L --> A[Accounting check<br/>money, stock and hours balance every day]
  L --> M[Metrics<br/>cash, profit, waiting, risk of running out]
  M --> R[Runner<br/>N futures × K plans, paired seeds]
  R --> O[Report<br/>ranges, worst cases, break-my-business]
```

**Engine core.** A pure function from (trade file, scenario, plan, seed) to an
event log. It has no I/O, no clock and no global state, so the same inputs
always give the same log.

**Building blocks.** The first trade uses five of the eight blocks:
- demand;
- bookings and queues (discrete events);
- staff and equipment;
- parts stock;
- money: invoices, payments, tax dates, payroll.
Repeat customers, prices with competitors, and shocks beyond a fixed list come
later.

**Trade file.** It declares:
- the blocks used and how they connect;
- starting ranges, with their sources;
- the changes an owner may try;
- the hard limits.
A JSON Schema validates it, and it contains no code. A second, very different
trade (an online store) must fit without engine changes, or the blocks are
wrong.

**Plans.** A plan is a list of actions with dates (hire, set a price, order
parts, accept a job). The baselines always run beside it:
- change nothing;
- a simple-rules sheet;
- a myopic policy that maximises each day's profit.

**Runner.** It runs N futures for each of K plans. Every plan sees the same
luck in a given future (common random numbers). It drops clearly losing plans
early and stops when more futures no longer change the answer.

## Determinism contract (both languages)

Every entity in a trade file has a stable integer `id` beside its display
`name`. Random keys, event order and output use the `id`, never the name, so
renaming an entity changes no result.

This is what makes the JavaScript and Rust engines comparable, and every
result reproducible.

| Rule | How |
| --- | --- |
| **Money is exact** | Integer agorot (cents) in safe integers: JavaScript `Number` up to 2⁵³, Rust `i64`. Percentages are integer basis points, and division rounds by one written rule (half away from zero). No floats in accounting. Both engines enforce the same limit: every value, intermediates and products included, must lie within ±(2⁵³ − 1). JavaScript checks `Number.isSafeInteger`; Rust uses `checked_*` arithmetic and also refuses any `i64` result beyond that bound, which it could hold but JavaScript could not. A breach stops the run in both, with the same error. The early-stopping sums (next rows) are the one exception: they use `BigInt` and checked `i128`. They fit only because the stopping metric has its own, tighter limit: each future's metric must lie within ±2³⁷ agorot (about 1.37 billion ILS), so each difference d lies within ±2³⁸, and at n = 100,000 the largest sum, S²·(n − 1), needs 126 bits (z²·n·Q needs 114). At the money limit of 2⁵³ it would need 156 bits, which `i128` cannot hold while `BigInt` would carry on. Both engines check the metric's limit on every future, and a breach stops the run in both, with the same error. |
| **Randomness is keyed, not sequential** | Each draw is a hash of (seed, entity id, purpose, day, draw number), as `Generations.java` already keys its draws by entity. The draw number counts the draws of that entity, purpose and day from 0, so two draws there never share a value. So a plan that changes the order of events still gives each customer the same luck on each day, but not each event: if a plan reorders two events of the same entity and purpose on one day, they swap draws. Where that matters, the draw is keyed by the event's own stable id instead of the count. The hash uses only 32-bit operations (`Math.imul` and `>>> 0` in JavaScript, `u32` wrapping in Rust), with published test vectors that both engines must reproduce. Its state is at least two 32-bit words (64 bits): with one word, different keys would share luck at the planned scale (about 2¹⁶ keys give even odds of a collision), and milestone 0 tests the width. Key fields are absorbed one after another through the mix, not combined by XOR (XOR lets two different keys give the same luck). This replaces simulator-rust.md's "one stream per world", so a plan and its alternatives share the luck of each future. |
| **Floats only where written down** | Sampling a distribution from a uniform draw uses a fixed formula on `f64`, with no fused multiply-add and no library function whose result can differ between platforms (`Math.exp`, `ln` and `pow` can). Where one is needed, a table or an integer approximation is part of the spec. |
| **Event order is total** | Events sort by (time, kind priority, sequence number). Ties never depend on sort stability or map order. Every collection is iterated in a defined id order in both languages (arrays indexed by id; never iteration over a JavaScript object's keys or a Rust `HashMap`). |
| **Reductions have a fixed order** | Results are collected per world in world order, and totals are summed in that order. Parallel runs split by contiguous world ranges and write results back in order. |
| **Early stopping at fixed points** | The runner decides only at the end of a 1,000-future block, from all completed futures summed in order. A parallel run finishes whole blocks before deciding, so 1 and 8 workers evaluate the same futures and give the same digest. |
| **Exact stopping formulas** | The metric is integer agorot (for example, cash at the year's end). At each block end with n ≥ 2,000 futures, the leader is the plan with the highest total (ties to the lower plan number). For each other plan j, d is the leader's metric minus j's in each future; S = Σd and Q = Σd² over the n futures, as exact integers (`BigInt`, `i128`). j is dropped when S > 0 and S²·(n − 1) > z²·(n·Q − S²) with z = 4, which says the mean of d exceeds 4 standard errors, with no division or square root. The run stops when one plan is left, or at n = 100,000. z = 4 is a fixed, conservative rule for repeated looks at many plans, not an exact error rate: milestone 2 measures how often it drops the truly best plan on invented shops (target: under 1%). **It sees only the variation it has seen, so it can drop a plan whose advantage lies in a rare event.** For example, a plan that costs 1 agora per future but avoids a 100,000-agorot loss with probability 1 in 10,000 is better by about 9 agorot per future, yet with probability 0.9999²⁰⁰⁰ ≈ 82% no such loss appears in the first 2,000 futures, every d is +1, n·Q − S² = 0, and the rule drops it at the first look. So a plan is never dropped while fewer than 30 of its futures have a d other than the most common value. Questions about rare events, such as a cash crisis or break-my-business, run every plan for all 100,000 futures without early stopping, and report each plan's count of futures with the bad event. |
| **Output is canonical** | One line per world, then a SHA-256 over the lines, plus one digest per block of 1,000 worlds, as in the benchmark proposal. Lines hold integers only (money in agorot, times in frames or seconds, shares in basis points); a float that must be reported is written as its 64-bit pattern in hex, because JavaScript and Rust print floats differently. This differs from the benchmark proposal's example line, which writes its drought and loss settings as decimal strings (`0.5`, `0.1`). The engine's state hash each day, as simulator-rust.md proposes, is kept for debugging and is not part of the digest. |
| **Versioned** | Engine version, trade file hash and scenario hash go into every result. |

## Order of work

Each milestone has a gate, which is the test that must pass before the next
milestone starts. Sizes are rough relative estimates (S is days, M is about a
week, L is several weeks), not measurements.

| # | Milestone | What gets built | Gate | Size |
| --- | --- | --- | --- | --- |
| 0 | **Spec** (no code) | Two pages: engine rules, trade file schema, plan and action format (v2's strict JSON protocol), the keyed-hash algorithm with test vectors, the money rounding rule | Owner approves | S |
| 1 | **JS reference engine** | `sim/core` (ES modules, no dependencies), an invented repair-shop trade file, the event log, the daily accounting check | 1. Money, stock and hours balance exactly on 100,000 random futures. 2. In a configuration where the M/M/c formulas hold, the mean wait over 100,000 simulated customers is within 3% of the formula, with arrivals sampled by the spec's own integer method (the contract bans `exp` and `ln`). 3. The same inputs give the same digest on Node 24 and in Chromium | M |
| 2 | **Runner and report** | Paired-seed Monte Carlo, the three baselines, early dropping of losing plans (at block ends), a break-my-business search (smallest shock that causes a cash crisis), a JSON and text report | Ladder step 2 from the proposal, on at least 300 invented shops with hidden facts, some of whose better plans pay off only through a rare event: it beats the simple rules, and its 80% ranges hold the truth 75–85% of the time (a perfectly calibrated simulator passes 97.5% of the time at n = 300, and only 60% at n = 20) | M |
| 3 | **Performance comparison, part A** (existing engine) | Build what `simulator-js-vs-rust-benchmark.md` describes, on `index.html`'s `simulate()`. That means the extracted reference, the parameterised engine, an optimised JavaScript version, and the line-by-line Rust port with Rayon and WebAssembly builds | Every implementation matches the reference digest, then the timings are recorded | M |
| 4 | **Rust prototype of the business core** | `sim-rs/`: one crate with no dependencies in its core. Rayon, wasm-bindgen, JNI and PyO3 sit behind features. It ports milestone 1's engine | It reproduces the JavaScript digests on all milestone 1 and 2 workloads, on Linux x86-64 and Android arm64 | L |
| 5 | **Performance comparison, part B** (business engine) | An optimised JavaScript business engine (typed arrays, no allocation per day) beside the reference, then the same protocol on the business workloads below | The decision rule (next section) | M |
| 6 | **Decision and integration** | Keep JavaScript, or switch the hot loop to Rust behind the same interface: a CLI, the browser (WebAssembly), Android (JNI) and Python (PyO3, for `model/`) | Owner decides from the milestone 3 and 5 results | M |
| 7 | **Aidal in the loop** | Observation and action JSON for Aidal's own model, as in PR #19's evaluation design. Aidal reads questions and explains; code calculates | Evaluation-design gates: zero safety, legal and privacy violations; beats myopic play on long-term pairs | M |

Milestones 1 and 3 can run in parallel: 3 uses the existing engine and needs
none of 1.

## Performance comparison on the business engine (milestone 5)

These run on the same machines and protocol as the benchmark proposal: the
equivalence gate first, then timing with in-process warm-up, and the median
with a bootstrap confidence interval.

| ID | Workload | Why |
| --- | --- | --- |
| B1 | One shop, one year by day, 10,000 futures × 1 plan | Cost per future-year |
| B2 | One shop, one year, 10,000 futures × 48 plans, paired | The example job from the proposal: "which of these plans" |
| B3 | Break-my-business search: 200 shock sizes × 1,000 futures | Many short runs |
| B4 | B2 with 1, 2, 4 and 8 workers (Rayon against JavaScript `worker_threads`) | Scaling across cores |
| B5 | B1 in a browser (JavaScript against WebAssembly) and on an Android phone (JavaScript against JNI) | The two places a shop owner would run it |

**Decision rule, set before running:** port the hot loop to Rust only if:
- the lower bound of the 95% confidence interval of the JS/Rust time ratio is
  at least 3 on B2 single-threaded, or on B4 at 8 workers, comparing the better
  of the two JavaScript engines with the better of the two Rust engines (port
  and optimised port); or Rust meets an interactive target the owner
  names (for example B1 within one second on a phone) where JavaScript does not;
- every engine passes the equivalence gate on every workload;
- and the build and licence cost is acceptable (simulator-rust.md: the nightly
  toolchain for WebAssembly threads, the 16 KB page flag on Android, UniFFI's
  MPL-2.0 text shipped with the APK).
Otherwise JavaScript stays and the comparison is re-run when the engine grows.

The proposal, a document outside this repository, timed a throwaway JavaScript
day model at 59% of C's speed. That suggests JavaScript may be enough, but the
figure cannot be reproduced from this repository and it was not this engine, so
it decides nothing here.

## Repository layout (proposed)

```text
sim/
  core/        engine, blocks, event queue, accounting check, keyed hash (ES modules)
  trades/      repair-shop.json, schema.json
  runner/      Monte Carlo runner, baselines, report
  test/        invariants, queue formulas, determinism digests, metamorphic checks
sim-rs/        Rust workspace: sim-core (no dependencies), sim-cli, bindings behind features
bench/         the JavaScript-versus-Rust comparison (both parts), workloads.json, results/
```

**CI:** Node 24 runs the JavaScript tests and digests. A pinned stable Rust
toolchain runs `cargo test`, the cross-language digest test and `cargo deny`
(licences). The WebAssembly and Android builds run in separate jobs.

## Tests that carry over from the existing simulators

| Existing practice | In the new engine |
| --- | --- |
| Random events keyed to each person (`android/src/Generations.java`) | Keyed hash per (entity, purpose, day), shared test vectors |
| A daily food accounting check that throws (`simulate()` in `index.html`), and a yearly conservation test with a 1e-7 tolerance (`android/test/Systems.java`) | Money, stock and hours checked exactly every simulated day, in both languages |
| Replays that use only what was known at the time (`world/REPLAY.md`) | The twelve-month replay (ladder step 4), once real records exist |
| Comparing with simple rules and reporting losses | The baselines that run beside every plan |

New tests:
- **Metamorphic checks:** renaming entities (their display names) or currency, or reordering
  irrelevant inputs, leaves the digest of decisions unchanged. Scaling all
  prices by 10 scales money results by 10.
- **Exploit hunt:** a search for plans with impossible profits, treated as
  engine bugs.

## Risks

- **A simulator is only as good as its rules.** Milestone 2's gate uses
  invented shops whose hidden facts the engine does not know. That catches
  some of this, not all. Real validation needs the replay with consenting
  shops (proposal stages 2 and later).
- **Cross-language determinism breaks on floats.** That is why the contract
  keeps money in integers and rules out platform-dependent math functions, and
  why the digest gate comes before any timing.
- **The port doubles the code to maintain.** That is why Rust is adopted only
  on the decision rule, and why the core stays small and pure.
- **Scope creep toward a digital twin.** Competitors, the wider economy and
  individual customer agents stay out until the ladder's earlier steps pass.

## Open decisions for the owner

1. Confirm option B and the first trade.
2. Approve milestone 0 (the spec) as the next step.
3. Name the interactive target for the phone.
4. Name the machine for the 8-core runs, and the phone for the Android runs.
5. Decide whether the comparison's part A (milestone 3) runs now, before the
   business engine exists.
