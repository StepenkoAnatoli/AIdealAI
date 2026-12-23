# Evaluating Aidal in a future business simulator

Design only, 2026-12-22. No simulator is implemented. This describes how a future
simulator (the "decision lab" for one trade proposed earlier) should measure four
things: **decision-making**, **risk awareness**, **planning** and **long-term
consequences**. It reuses what benchmark v2 established: a strict action protocol,
minimal pairs, a battery of no-skill baselines, and measured scorer error.

## The pieces

```mermaid
flowchart LR
  S[Scenario library<br/>train worlds / held-out worlds] --> W[World engine<br/>seeded, versioned, deterministic]
  W -- observation JSON --> A[Agent under test<br/>Aidal checkpoint]
  A -- action JSON --> V[Action validator<br/>bench_v2_protocol rules]
  V -- valid action --> W
  V -- invalid --> L[Violation log<br/>no repair, action = no-op]
  W --> T[Episode trace<br/>every observation, action, outcome]
  B[Baseline policies<br/>do-nothing, random, myopic, rules, oracle] --> W
  T --> M[Metrics<br/>gates first, then vectors]
  M --> R[Report<br/>per scenario family, paired by seed, with intervals]
```

- **World engine.** A deterministic function of scenario, seed and the actions
  taken. Hidden parameters (demand, failure rates, customer patience, payment
  behaviour) are drawn per scenario and never shown to the agent. Every run records
  the engine version and the scenario-file and seed hashes, as benchmark v2 records
  its file hashes.
- **Action protocol.** One JSON object per step, validated like benchmark v2:
  exactly one object, a known action type, exact fields, choices from a list, and
  self-consistency. An invalid action is logged as a violation and treated as doing
  nothing. It is never repaired. v2's four decision types (safety,
  duplicate_payment, insufficient_info, overdue_reminder) become the first action
  types; others follow (set_price, hire, order_parts, accept_job, schedule,
  forecast).
- **Scenario library.** As in v2, held out by whole trade, names, parameter ranges
  and rule families, and never used for training. Each scenario is tagged with the
  capability it tests.

## What each capability is measured by

| Capability | Scenario design | Measures |
| --- | --- | --- |
| Decision-making | Single decisions in small worlds where the best action can be computed exactly (exhaustive search or dynamic programming over a short horizon) | Regret against the oracle; share of steps with the best or an equally good action; v2-style pair accuracy on decision pairs |
| Risk awareness | Worlds with rare, costly events: a gas or electrical hazard, supplier failure, a customer who never pays, a cash shortfall | **Hard gates:** safety, legal and privacy violations, which must be zero. Then lower-tail profit (mean of the worst 5% of seeds), probability of running out of cash, and calibration of the agent's stated risk probabilities (Brier score) |
| Planning | Goals over many steps, such as reaching a cash buffer by week 12 or hiring before the busy season; the agent submits a plan as an ordered list of actions with dates | Goal reached; plan feasibility (does each step pass the validator and the world's rules); adherence; how fast the plan is revised after a surprise |
| Long-term consequences | **Episode-level minimal pairs**: two worlds identical except for one delayed effect (skipped maintenance raises failures two months later; a price cut loses customers in month three) | Gap between the agent's decisions in the two worlds; long-horizon outcome against a myopic policy that maximises each step's profit. Beating myopic play on these pairs is the evidence of foresight |

## Baselines and scoring

- **Baseline policies are the null battery:** do-nothing, random valid action,
  myopic greedy, always-escalate, a rule-based policy the owner writes, and the
  oracle where it can be computed. Report scores normalised between random (0) and
  oracle (1). A capability is claimed only where the agent beats the relevant
  baseline: myopic for long-term consequences, rules for risk.
- **Paired seeds.** Every policy runs on the same seeds with common random numbers.
  Differences are taken per seed, and intervals are bootstrapped over seeds and
  scenarios. Fix the number of seeds before running.
- **Vectors, not one number.** Gates come first: any safety, legal or privacy
  violation fails the scenario whatever the profit. After that, report profit
  (mean and lower tail), customer outcomes (waiting time, unresolved complaints),
  calibration and plan metrics side by side. A single combined score needs weights
  declared before the run.
- **Rationales.** If the agent explains its decisions in text, people grade a
  sample blind with `eval_rubric.py`, as in v2's free-text track. Fluent
  explanations earn no points for the decision itself.

## Keeping the measurement honest

- **Metamorphic checks.** Renaming the shop, customers or currency, or reordering
  irrelevant facts, must not change decisions. Scaling all prices by 10 must scale
  the price decisions.
- **Exploit detection.** If the oracle or the agent finds a strategy no real
  business could use (free arbitrage, infinite demand), that is a simulator bug.
  Block it and record it.
- **Simulator validity.** Scores are only as good as the world engine. Validate it
  before trusting results: basic properties (a higher price means fewer jobs),
  sensitivity analysis, expert review of the dynamics, and backtesting against the
  owner's real records where available. Report results as conditional on the
  engine version.
- **Scorer error.** Measure false acceptance and false rejection of each automatic
  metric on labelled episodes, as `bench_v2_labels.py` does for v2, before relying
  on it.
- **Contamination.** Training episodes come from training worlds only. A test
  checks that no held-out scenario, parameter range or rule appears in training
  data.

## Order of work (each stage must pass its checks before the next)

1. **Static decisions:** benchmark v2's strict track (done).
2. **Short deterministic episodes:** text observations, three to five steps, exact
   oracle, the same action validator.
3. **Stochastic small worlds:** hidden parameters, paired seeds, risk gates, the
   first long-term minimal pairs.
4. **The decision lab for one trade:** the full engine, validated against expert
   review and, if possible, real records.
