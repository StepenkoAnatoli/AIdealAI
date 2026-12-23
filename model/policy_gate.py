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

  python3 model/policy_gate.py run-file --run v9-C --corpus <corpus.records.jsonl>
      [--tokenizer-from <folder>] [--finetune-from <checkpoint>] > approved-run.json
  then train with python3 model/train.py --run v9-C ... and AIDAL_APPROVED_RUN=approved-run.json
"""
import datetime
import hashlib
import json
import os
from pathlib import Path

VAR = "AIDAL_TRAINING_APPROVED"
RUN_VAR = "AIDAL_APPROVED_RUN"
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


def run_file(run, approval, corpus, tokenizer_from=None, finetune_from=None):
    """The run file the owner approves: the approval text and the hashes of the lock, the corpus, a reused
    tokenizer (None: train a new one from this corpus) and a parent checkpoint (None: from scratch)."""
    return {"run": run, "approval": approval, "lock_sha256": sha256_file(LOCK_PATH),
            "corpus_sha256": sha256_file(corpus), "tokenizer_sha256": _tokenizer(tokenizer_from),
            "parent_sha256": _parent(finetune_from)}


def require_approved_data(approval, corpus, tokenizer_from=None, finetune_from=None, run=None):
    """train.py calls this before it reads the corpus, a tokenizer or a parent checkpoint. `run` is the
    name train.py was given (--run); it must be the run file's. Returns the run file, with its own hash,
    which every checkpoint records so that --resume continues only a checkpoint this run file made."""
    path = os.environ.get(RUN_VAR, "").strip()
    if not path:
        raise SystemExit(f"Stop: no approved data. Set {RUN_VAR} to the run file the owner approved "
                         "(python3 model/policy_gate.py run-file ...; POLICY.md).")
    name = run
    run = json.loads(Path(path).read_text(encoding="utf-8"))
    run["run_file_sha256"] = sha256_file(path)
    problems = []
    if not name or run.get("run") != name:
        problems.append(f"the run file approves run {run.get('run')!r}, not {name!r} (train.py --run)")
    if run.get("approval") != approval:
        problems.append(f"the run file's approval is not {VAR}'s text")
    if sha256_file(LOCK_PATH) != run.get("lock_sha256"):
        problems.append("datasets.lock.json is not the one the run was approved with")
    if Path(corpus).suffix != ".jsonl":
        problems.append("the corpus is legacy text with no recorded sources; train on a JSONL corpus of records")
    elif sha256_file(corpus) != run.get("corpus_sha256"):
        problems.append("the corpus is not the one the run file names")
    else:
        lock = json.loads(LOCK_PATH.read_text(encoding="utf-8")).get("datasets", {})
        sources = {}
        with open(corpus, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    source = json.loads(line).get("source")
                    sources[source] = sources.get(source, 0) + 1
        for source, n in sorted(sources.items(), key=str):
            status = lock.get(source, {}).get("status", "not in datasets.lock.json")
            if status != "approved":
                problems.append(f"{n} records from {source!r} ({status})")
    if _tokenizer(tokenizer_from) != run.get("tokenizer_sha256"):
        problems.append("the tokenizer is not the one the run file names (null: a new one from this corpus)")
    if _parent(finetune_from) != run.get("parent_sha256"):
        problems.append("the parent checkpoint is not the one the run file names (null: from scratch)")
    if problems:
        raise SystemExit("Stop: this run's data is not what the owner approved:\n- " + "\n- ".join(problems))
    return run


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
    args = ap.parse_args()
    approval = require_training_approval()
    print(json.dumps(run_file(args.run, approval, args.corpus, args.tokenizer_from, args.finetune_from), indent=2))


if __name__ == "__main__":
    main()
