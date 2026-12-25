"""POLICY.md stops training until the owner approves a run in writing.

Every way to train calls this first: train.py, the Modal launchers (locally in launch(), and again inside
the container, since `modal run` would call the job directly), the notebooks and vast_v7.sh. The owner
approves a run by setting AIDAL_TRAINING_APPROVED to the approval itself, for example
"owner, 2027-01-05: v9-T, POLICY.md section 7 exception". That is the owner's statement, not a check of
the data: it stops a run nobody approved, and the run's record should quote it.

The data is checked separately, where train.py reads it (require_approved_data): the corpus must be the
one the run file AIDAL_APPROVED_RUN names, by hash, and every record's source must be approved in
datasets.lock.json; a reused tokenizer and a parent checkpoint must be the ones it names. Fable's review of
#29 found that, without this, any approval text let build-corpus.cjs, v7.py, v8.py and v8b.py train on data
POLICY.md bars. A hash proves which bytes were approved, not that approving them was right: that is the
owner's decision, recorded in the lock. Standard library only.

The run file also binds the training configuration (the v9-C decision on the gate, 24 December 2026): the
seed, sequence length, optimiser, learning rate, batch, steps, mix, early stopping (patience, min_delta) and
device, by hash, and a token cap; and any parent split (train.py --parent-split) by its hash. train.py
refuses any other configuration, and more tokens than the cap (require_approved_config), before its first
step. `steps` is the schedule's length (train.py --schedule-steps, or --steps on a fresh run); the tokens
are those the run will have trained on, steps x batch x sequence length, resumes included. The model's size
(--dim, --layers, --vocab-size) is not bound: the v9-C decision names the fields above.

The run file also records the benchmark fingerprint check (benchmark_fingerprints.py, the owner's request of
24 December 2026): run-file scans the corpus for Aidal-Benchmark's fingerprinted 8-word runs and its canary,
makes no run file if any record holds one, and records the fingerprint file's hash and the corpus it checked.
train.py refuses a run file without that record, or one for another corpus. The fingerprint file stays outside
this repository; a run file made before the check existed must be made again.

The owner's approval binds the whole run file (GPT's review of 631436b; break-test F10 of d7ba0a9: a token cap
raised in the run file passed). Every field but the approval is hashed into plan_sha256, and the approval
text must quote that hash: run-file stops, naming the hash, until AIDAL_TRAINING_APPROVED quotes it, and
train.py refuses a run file whose fields no longer hash to it, or whose approval does not quote it. Editing
the cap, the corpus hash or any other field then needs a new approval from the owner.

  python3 model/policy_gate.py run-file --run v9-C --corpus <arm-80-20.records.jsonl> --seed 42 --ctx 256
      --optimiser adamw --lr 0.0015 --batch 16 --steps 5000 --mix 80/20 --patience 10 --min-delta 0.0
      --device cpu --token-cap 20480000 --arm 80-20
      --benchmark-fingerprints <outside the repository>/fingerprints.json
      [--tokenizer-from <folder>] [--finetune-from <checkpoint>] [--parent-split <split.json>] --out approved-run.json
  The first call stops and names the plan's hash; the owner approves by quoting it, for example
  AIDAL_TRAINING_APPROVED="owner, 2027-01-05: approve v9-C, plan_sha256 <hash>", then the same call again.
  then train with python3 model/train.py --run v9-C --seed 42 --mix 80/20 ... and
  AIDAL_APPROVED_RUN=approved-run.json
"""
import datetime
import hashlib
import re
import json
import os
from pathlib import Path

import benchmark_fingerprints as fingerprint_check

VAR = "AIDAL_TRAINING_APPROVED"
RUN_VAR = "AIDAL_APPROVED_RUN"
# A corpus holding a v9 record must be an arm of the committed experiment manifest, at that arm's mix (GPT's review
# of 7de46fe: the shared holdout, or the unsampled corpus, passed every check). The books need one too: a record's
# source is its own label, so dialogue relabelled as the books was approved with no arm (GPT's review of b11aa03).
ARMS_PATH = Path(__file__).resolve().parent / "v9-english" / "arms.json"
LOCK_PATH = Path(__file__).resolve().parent / "datasets.lock.json"
HISTORICAL = ("Stop: {name} is the record of an earlier run. Its data (the core dialogues, Smol-Magpie-Ultra, "
              "FineWeb-Edu, the v8 templates) is barred by POLICY.md and datasets.lock.json, so it no longer "
              "trains. Train with train.py on a corpus whose sources datasets.lock.json approves.")


def today():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def require_training_approval():
    note = os.environ.get(VAR, "").strip()
    if not note:
        raise SystemExit(f"Stop: POLICY.md stops training until the owner approves a run in writing. Set {VAR} "
                         "to that approval (who, when, which run, and the POLICY.md section 7 exception if one is "
                         "needed), then run again.")
    return note


def check_remote(dashboard_checked, training_approved):
    """Inside the Modal container: refuse unless launch() passed today's dashboard check and the approval,
    then hand the approval to train.py through the environment."""
    if dashboard_checked != today() or not (training_approved or "").strip():
        raise SystemExit("Stop: start this job with launch() (python model/modal_v*.py), never `modal run`: "
                         "it checks the spend limit and the owner's approval first.")
    os.environ[VAR] = training_approved


def refuse_historical(name):
    """The v7 and v8 launchers rebuild corpora POLICY.md now bars; they stop before downloading anything."""
    raise SystemExit(HISTORICAL.format(name=name))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _tokenizer(folder):
    return None if not folder else sha256_file(Path(folder) / "tokenizer.model")


def _parent(path):
    return None if not path else sha256_file(path)


OPTIMISERS = ("adamw", "muon+adamw")  # train.py's AdamW, or --muon: Muon for 2D weights, AdamW for the rest
DEVICES = ("cpu", "cuda")  # train.py --device


def _mix(mix):
    """books/dialogue as whole percentages summing to 100 (build_v9_english.py sample names its arms so)."""
    m = re.fullmatch(r"(\d{1,3})/(\d{1,3})", mix) if type(mix) is str else None
    return bool(m) and int(m[1]) + int(m[2]) == 100


def _whole(value):
    return type(value) is int and value > 0


def training_config(*, seed, sequence_length, optimiser, lr, batch, steps, mix, patience, min_delta, device):
    """The training configuration a run file binds: every field required, each checked. patience and min_delta
    are train.py's early stopping (GPT's review of a2419a6): they decide when a run stops. device too (GPT's
    review of 3cf52de): train.py trains in bfloat16 autocast on the CPU and in float32 on CUDA."""
    config = dict(seed=seed, sequence_length=sequence_length, optimiser=optimiser, lr=lr, batch=batch, steps=steps,
                  mix=mix, patience=patience, min_delta=min_delta, device=device)
    problems = [k for k in ("sequence_length", "batch", "steps") if not _whole(config[k])]
    if type(seed) is not int or seed < 0:
        problems.append("seed")
    if optimiser not in OPTIMISERS:
        problems.append("optimiser")
    if type(lr) is not float or not 0 < lr < float("inf"):  # nan fails both comparisons
        problems.append("lr")
    if mix is not None and not _mix(mix):
        problems.append("mix")
    if type(patience) is not int or patience < 0:
        problems.append("patience")
    if type(min_delta) is not float or not 0 <= min_delta < float("inf"):
        problems.append("min_delta")
    if device not in DEVICES:
        problems.append("device")
    if problems:
        raise SystemExit("Stop: a training configuration needs " + ", ".join(problems) + " in the form train.py uses "
                         "(whole numbers above 0, a seed and a patience of 0 or more, an lr above 0 and a min_delta of 0 or "
                         f"more as decimals, an optimiser in {OPTIMISERS}, a device in {DEVICES}, a mix as books/dialogue percentages summing to 100, such as 80/20, or none).")
    return config


def config_sha256(config):
    return hashlib.sha256(json.dumps(config, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


NOT_PLAN = ("approval", "plan_sha256", "run_file_sha256")  # run_file_sha256: added when the file is read


def plan_sha256(run):
    """The hash of every field of a run file but the approval: what the owner's approval quotes."""
    plan = {k: v for k, v in run.items() if k not in NOT_PLAN}
    return hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _v9(source):
    """Whether a record's source is a v9 one (it ends -v9). A record names its own source, and nothing checks
    that name, so a v9 corpus is trusted only as an arm of ARMS_PATH, the builder's output, hashed there: dialogue
    relabelled as the books (GPT's review of b11aa03, B1) is then not that arm's file."""
    return isinstance(source, str) and source.endswith("-v9")


def _has_v9(corpus):
    """Whether a JSONL corpus holds a record from a v9 source, the books included."""
    if Path(corpus).suffix != ".jsonl":
        return False
    with open(corpus, encoding="utf-8") as f:
        return any(_v9(json.loads(line).get("source")) for line in f if line.strip())


def _arm(name, data=None):
    """The arm `name` of the experiment manifest (ARMS_PATH, or its bytes `data`): the manifest's hash, the arm's
    file hash and mix (books/dialogue) and the holdout's hash, as the plan records them."""
    data = ARMS_PATH.read_bytes() if data is None else data
    manifest = json.loads(data.decode("utf-8"))
    arm, files = manifest.get("arms", {}).get(name), manifest.get("files", {})
    if not isinstance(arm, dict) or f"arm-{name}.records.jsonl" not in files:
        raise SystemExit(f"Stop: {ARMS_PATH.name} has no arm {name!r} (it has {', '.join(manifest.get('arms', {}))}).")
    mix = f"{round(arm['mix']['books'] * 100)}/{round(arm['mix']['dialogue'] * 100)}"
    return {"arms_sha256": hashlib.sha256(data).hexdigest(), "name": name, "mix": mix,
            "file_sha256": files[f"arm-{name}.records.jsonl"], "holdout_sha256": files.get("holdout.records.jsonl")}


def _arm_problems(arm, corpus_sha256, mix, v9):
    """Why a corpus is not the arm a run names; [] when it is, or when it holds no v9 record and names none."""
    if arm is None:
        return [f"the corpus holds v9 records (books or dialogue), so it must be an arm of {ARMS_PATH.name}: name it "
                "with run-file --arm (a record's source label is not checked; the arm's file hash is)"] if v9 else []
    problems = []
    if corpus_sha256 == arm.get("holdout_sha256"):
        problems.append("the corpus is the shared holdout, which no arm trains on")
    elif corpus_sha256 != arm.get("file_sha256"):
        problems.append(f"the corpus is not arm {arm.get('name')}'s file (an unsampled corpus or another arm)")
    if mix != arm.get("mix"):
        problems.append(f"the mix is {mix!r}; arm {arm.get('name')} is {arm.get('mix')}")
    return problems


def run_plan(run, corpus, tokenizer_from=None, finetune_from=None, *, config, token_cap, parent_split=None, arm=None,
             benchmark_fingerprints):
    """What the owner approves: the run's name and the hashes of the lock, the corpus, a reused tokenizer
    (None: train a new one from this corpus), a parent checkpoint (None: from scratch) and a parent split
    (train.py --parent-split, which decides which records train and which validate; None: none); the training
    configuration, with its hash, and the token cap; for a corpus with a v9 record, the arm of ARMS_PATH it is; and the benchmark
    fingerprint check of the corpus (no plan, and so no run file, if the corpus holds Aidal-Benchmark text)."""
    config = training_config(**config)
    if not _whole(token_cap):
        raise SystemExit("Stop: the token cap must be a whole number above 0.")
    corpus_sha256 = sha256_file(corpus)
    arm = _arm(arm) if arm is not None else None
    problems = _arm_problems(arm, corpus_sha256, config["mix"], _has_v9(corpus))
    if problems:
        raise SystemExit("Stop: " + "; ".join(problems) + ".")
    return {"run": run, "lock_sha256": sha256_file(LOCK_PATH), "arm": arm,
            "corpus_sha256": corpus_sha256, "tokenizer_sha256": _tokenizer(tokenizer_from),
            "parent_sha256": _parent(finetune_from), "parent_split_sha256": _parent(parent_split),
            "training_config": config,
            "training_config_sha256": config_sha256(config), "token_cap": token_cap,
            "benchmark_fingerprints": fingerprint_check.require_clean(corpus, benchmark_fingerprints)}


def run_file(run, approval, corpus, tokenizer_from=None, finetune_from=None, *, config, token_cap, parent_split=None,
             arm=None, benchmark_fingerprints):
    """The run file: the plan (run_plan), the owner's approval, which must quote the plan's hash, and that
    hash."""
    plan = run_plan(run, corpus, tokenizer_from, finetune_from, config=config, token_cap=token_cap,
                    parent_split=parent_split, arm=arm, benchmark_fingerprints=benchmark_fingerprints)
    h = plan_sha256(plan)
    if h not in (approval or ""):
        raise SystemExit(f"Stop: the approval does not quote this run's plan. Its hash is plan_sha256 {h}. The owner "
                         f"approves the plan by quoting it in {VAR} (for example \"owner, <date>: approve {run}, "
                         f"plan_sha256 {h}\"); then run run-file again.")
    return {"run": run, "approval": approval, **{k: v for k, v in plan.items() if k != "run"}, "plan_sha256": h}


def require_approved_data(approval, corpus, tokenizer_from=None, finetune_from=None, run=None, parent_split=None):
    """train.py calls this before it reads the corpus, a tokenizer or a parent checkpoint. `run` is the
    name train.py was given (--run); it must be the run file's. Returns the run file, with its own hash,
    which every checkpoint records so that --resume continues only a checkpoint this run file made."""
    path = os.environ.get(RUN_VAR, "").strip()
    if not path:
        raise SystemExit(f"Stop: no approved data. Set {RUN_VAR} to the run file the owner approved "
                         "(python3 model/policy_gate.py run-file ...; POLICY.md).")
    name = run
    data = Path(path).read_bytes()  # one read: hashed and parsed
    try:  # utf-8-sig: `> file` in PowerShell 7 writes a byte-order mark (Fable's correctness review of 1678f36)
        run = json.loads(data.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError):
        raise SystemExit(f"Stop: {path} is not a UTF-8 JSON run file. Windows PowerShell 5.1 writes `>` as UTF-16; "
                         "make it with `policy_gate.py run-file ... --out FILE` instead.")
    if not isinstance(run, dict):
        raise SystemExit(f"Stop: {path} is not a UTF-8 JSON run file (an object).")
    run["run_file_sha256"] = hashlib.sha256(data).hexdigest()
    problems = []
    if not name or run.get("run") != name:
        problems.append(f"the run file approves run {run.get('run')!r}, not {name!r} (train.py --run)")
    if run.get("approval") != approval:
        problems.append(f"the run file's approval is not {VAR}'s text")
    lock_bytes = LOCK_PATH.read_bytes()  # one read: hashed and parsed (GPT's review of 7de46fe)
    if hashlib.sha256(lock_bytes).hexdigest() != run.get("lock_sha256"):
        problems.append("datasets.lock.json is not the one the run was approved with")
    if Path(corpus).suffix != ".jsonl":
        problems.append("the corpus is legacy text with no recorded sources; train on a JSONL corpus of records")
    elif sha256_file(corpus) != run.get("corpus_sha256"):
        problems.append("the corpus is not the one the run file names")
    else:
        lock = json.loads(lock_bytes.decode("utf-8")).get("datasets", {})
        sources = {}
        with open(corpus, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    source = json.loads(line).get("source")
                    sources[source] = sources.get(source, 0) + 1
        arm = run.get("arm")
        if arm is not None:
            if not isinstance(arm, dict):
                problems.append("the run file's arm is not a record")
                arm = {}
            elif hashlib.sha256(ARMS_PATH.read_bytes()).hexdigest() != arm.get("arms_sha256"):
                problems.append(f"{ARMS_PATH.name} is not the manifest the run was approved with")
        problems += _arm_problems(arm, run.get("corpus_sha256"), (run.get("training_config") or {}).get("mix"),
                                  any(_v9(s) for s in sources))
        for source, n in sorted(sources.items(), key=str):
            status = lock.get(source, {}).get("status", "not in datasets.lock.json")
            if status != "approved":
                # a source the lock names is the lock's text; any other came from the corpus, so it is named by a
                # hash prefix, never printed (Fable review of dbc6821)
                name = repr(source) if source in lock else ("a source hashing to " + hashlib.sha256(
                    json.dumps(source, ensure_ascii=False).encode("utf-8")).hexdigest()[:12])
                problems.append(f"{n} records from {name} ({status})")
    if _tokenizer(tokenizer_from) != run.get("tokenizer_sha256"):
        problems.append("the tokenizer is not the one the run file names (null: a new one from this corpus)")
    if _parent(finetune_from) != run.get("parent_sha256"):
        problems.append("the parent checkpoint is not the one the run file names (null: from scratch)")
    if "parent_split_sha256" in run and _parent(parent_split) != run["parent_split_sha256"]:
        problems.append("the parent split is not the one the run file names (null: none)")
    for key in ("training_config", "training_config_sha256", "token_cap", "parent_split_sha256"):
        if key not in run:
            problems.append(f"the run file has no {key} (made before the run file bound the training configuration; "
                            "make it again with policy_gate.py run-file)")
    check = run.get("benchmark_fingerprints")
    if not isinstance(check, dict):
        problems.append("the run file records no benchmark fingerprint check (made before the check existed; make it "
                        "again with policy_gate.py run-file --benchmark-fingerprints)")
    elif (check.get("corpus_sha256") != run.get("corpus_sha256") or check.get("matches") != 0
          or not _whole(check.get("runs")) or not isinstance(check.get("splits"), list) or not check["splits"]):
        problems.append("the run file's benchmark fingerprint check is not a clean check of this corpus (its corpus hash, "
                        "matches 0, a number of runs above 0 and the splits it covers)")
    elif (fingerprint_check.pinned(check.get("file_sha256")) or {}).get("status") != "approved":
        # GPT's review of 7c8041e: the pin approves an export, and an export revoked since stops the training too
        problems.append(f"the benchmark fingerprint export the run file names is not approved in "
                        f"{fingerprint_check.PIN_PATH.name} now")
    else:
        # GPT's review of 2fcfc0c (B1): the entry approved now must still describe the export the check used
        entry = fingerprint_check.pinned(check["file_sha256"])
        changed = [k for k in fingerprint_check.PINNED if k not in check or entry.get(k) != check[k]]
        if changed:
            problems.append(f"the benchmark fingerprint export's pin in {fingerprint_check.PIN_PATH.name} no longer "
                            f"describes the export the run file's check used ({', '.join(changed)}; a run file made "
                            "before the check recorded them: make it again with policy_gate.py run-file)")
    plan = plan_sha256(run)
    if run.get("plan_sha256") != plan:
        problems.append("the run file's fields do not hash to its plan_sha256 (it was edited after it was made, or made "
                        "before the approval bound the plan; make it again with policy_gate.py run-file)")
    elif plan not in (approval or ""):
        problems.append(f"the owner's approval ({VAR}) does not quote this run's plan_sha256")
    if problems:
        raise SystemExit("Stop: this run's data is not what the owner approved:\n- " + "\n- ".join(problems))
    return run


def require_approved_config(run, config, tokens):
    """train.py calls this before its first step, once it knows the configuration it will train with (a
    resume takes the seed and the schedule from its checkpoint) and the tokens the run will have trained on by
    the end of this invocation. `run` is what require_approved_data returned."""
    config = training_config(**config)
    approved, problems = run.get("training_config") or {}, []
    if config_sha256(approved) != run.get("training_config_sha256"):
        problems.append("the run file's training_config does not match its hash, training_config_sha256 (it was edited)")
    elif config_sha256(config) != run["training_config_sha256"]:
        named = [f"{key} is {config.get(key)!r}; the run file approves {approved.get(key)!r}"
                 for key in sorted(set(config) | set(approved)) if config.get(key) != approved.get(key)]
        # values can compare equal and still hash apart (1 and 1.0, True and 1): the hash decides
        problems.extend(named or ["the configuration does not hash to the run file's training_config_sha256 "
                                  f"(this run: {config}; the run file: {approved})"])
    cap = run.get("token_cap")
    if not _whole(cap):
        problems.append("the run file's token cap is not a whole number above 0")
    elif tokens > cap:
        problems.append(f"{tokens:,} tokens (steps x batch x sequence length) is over the run file's token cap of {cap:,}")
    if problems:
        raise SystemExit("Stop: this run's training is not what the owner approved:\n- " + "\n- ".join(problems))


def run_sha256(run):
    """The hash of the run file require_approved_data read: what a checkpoint records as its approval."""
    return run["run_file_sha256"]


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Print the run file for the owner to approve.")
    sub = ap.add_subparsers(dest="command", required=True)
    rf = sub.add_parser("run-file")
    rf.add_argument("--run", required=True)
    rf.add_argument("--corpus", required=True)
    rf.add_argument("--tokenizer-from")
    rf.add_argument("--finetune-from")
    rf.add_argument("--parent-split", help="train.py --parent-split, if the run uses one")
    rf.add_argument("--seed", type=int, required=True, help="train.py --seed (a fresh run without it uses 7)")
    rf.add_argument("--ctx", type=int, required=True, help="the sequence length, train.py --ctx")
    rf.add_argument("--optimiser", choices=OPTIMISERS, required=True, help="muon+adamw is train.py --muon")
    rf.add_argument("--lr", type=float, required=True)
    rf.add_argument("--batch", type=int, required=True, help="train.py's batch (16)")
    rf.add_argument("--steps", type=int, required=True, help="the schedule's length, train.py --schedule-steps")
    rf.add_argument("--mix", required=True, help="the books/dialogue mix, train.py --mix (for example 80/20)")
    rf.add_argument("--patience", type=int, required=True, help="train.py --patience (its default is 10)")
    rf.add_argument("--min-delta", type=float, required=True, help="train.py --min-delta (its default is 0.0)")
    rf.add_argument("--device", choices=DEVICES, required=True, help="train.py --device")
    rf.add_argument("--token-cap", type=int, required=True, help="most tokens the run may train on")
    rf.add_argument("--arm", help="the arm of model/v9-english/arms.json the corpus is (80-20, 60-40): needed for a "
                    "corpus with a v9 record, books or dialogue")
    rf.add_argument("--benchmark-fingerprints", required=True,
                    help="the file `python -m aidalbench fingerprints` wrote, outside this repository")
    rf.add_argument("--out", help="write the run file here as UTF-8 (default: print it)")
    args = ap.parse_args()
    approval = require_training_approval()
    config = dict(seed=args.seed, sequence_length=args.ctx, optimiser=args.optimiser, lr=args.lr, batch=args.batch,
                  steps=args.steps, mix=args.mix, patience=args.patience, min_delta=args.min_delta,
                  device=args.device)
    text = json.dumps(run_file(args.run, approval, args.corpus, args.tokenizer_from, args.finetune_from,
                               config=config, token_cap=args.token_cap, parent_split=args.parent_split,
                               arm=args.arm, benchmark_fingerprints=args.benchmark_fingerprints), indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8", newline="\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
