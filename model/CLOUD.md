# Aidal v7-C on a single GPU

**Do not train from this page (23 December 2026).** The v9 phase is approved, but re-scoring comes first and this page's run used data POLICY.md now bars: v7.py, v8.py and v8b.py refuse to train, and train.py trains only on a corpus whose sources model/datasets.lock.json approves. See [HANDOFF.md](../HANDOFF.md) and [POLICY.md](../POLICY.md). This page is kept as the record of how the run was made.

All three paths run the same v7.py, with up to 24,000 steps from scratch and
1,500 dialogue steps. No v6 weights are needed. FineWeb is removed in phase
two, so the dialogue records inherit their original train or validation
assignment. Validation losses from different populations are not comparable.

## Modal Starter

Use the [CPU launcher](Modal.ipynb) in Colab or run these commands from a
clean checkout in a terminal with Python 3.11 or 3.12.

```bash
python -m pip install modal==1.7.1
modal token new --expires-in 6h
python model/modal_v7.py
```

In [Usage & Billing](https://modal.com/settings/usage), check the same
workspace printed by the script. Verify Starter includes $30 compute credit
this month with at least $8 left and set the **spend limit** to **$0**
before confirming. This affects the entire workspace. If unavailable, stop.
The usage budget is a separate pre-credit limit. The SDK checks current
metered usage and billed cost, but cannot verify the grant or spend limit,
so the launchers refuse to start until you record that you checked both
today: `export AIDAL_MODAL_DASHBOARD_CHECKED=YYYY-MM-DD` (today's UTC date).
That and the confirmation are manual checks, not a billing guarantee.

Training also needs the owner's written approval (POLICY.md):
`export AIDAL_TRAINING_APPROVED="who, when, which run, which exception"`.
Start a job only with `python model/modal_v*.py`, never `modal run` or
`modal deploy`: those call the job directly and skip both checks, so the job
refuses to start unless `launch()` passed it today's dashboard check and the
approval.

One L4 with four CPU cores and 32 GiB RAM runs for up to three hours per
invocation. The $8 margin is conservative at current rates. Interruptions
can restart work. Once submitted, a detached run can continue after local
disconnect. Monitor the app and logs in the Modal dashboard. A submitted
call alone does not establish training progress. Verify step output and a
checkpoint. Stop the app from the dashboard if needed.

The volume aidal-v7-c receives periodic background commits and a final
explicit commit on normal exit or a caught error. Abrupt termination can
lose recent steps. Never launch two writers. After the old app stops, rerun
with the same volume and revision. To export into an empty directory use
`modal volume get aidal-v7-c / ./export`. Check transfer charges first.

## Vast.ai

Use an existing Linux CUDA PyTorch instance with Python 3.11 or 3.12,
PyTorch 2.8, Node 18+, flock, internet, persistent disk and enough host RAM
(allow 32 GiB RAM and 40 GB free disk as a starting point). Check CUDA
support for the selected card. From this checkout run

```bash
bash model/vast_v7.sh /workspace/Aidal-runs
```

This runs on the selected machine and never provisions one. The local
lock protects against duplicate launches on that filesystem. Monitor
billing separately. Copy results off the host before destroying it.
Stopped instances can still incur storage costs.

## Colab and recovery

[Aidal.ipynb](Aidal.ipynb) continues to use a Colab T4 and Drive.
For migration, stop the old process, wait for writes to complete and copy
the entire v7-c and v7-c-sft directories (if present) under the destination
root. Preserve sources.json, both JSONL files, splits, tokenizer files and
both checkpoints. Never combine partial copies or download untrusted
checkpoints. Older dialogue runs without the inherited split need a fresh
v7-c-sft directory after backing up the old one. Keep v7-c intact.
Different GPU types and software versions can change numerical results.
Inspect v7-c-sft/greedy.json after completion. Keep all data and weights
outside Git.
