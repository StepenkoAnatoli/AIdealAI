# Blind adversarial review of benchmark v3 (round 3, 2026-12-22)

A separate Claude agent wrote these files. It worked only from a written SPEC
(the reply protocol, the allowed tools, the list of natural intermediate steps
per question type), the questions with their answers, and `tools.py`. It never
saw the scorer or the generator.

- `round3-cases.jsonl`: 2,038 replies, each with the item it answers, the
  SHA-256 of that item's question as the reviewer saw it, the reviewer's
  label (`pass` or `fail`) and its reason. A reason starting with `BORDERLINE`
  means the reviewer judged that the label depends on how the SPEC is read.
- `shortcuts.py`: the reviewer's shallow rules, each a guess from the question
  text alone.

Score them with:

```sh
python model/bench_v3_labels.py adversarial
```

That command scores only cases whose item's question is unchanged since the
review, and runs the rules on the frozen items. The labels follow the SPEC's
list of steps, so they test the scorer against that list, not the list itself.
Results and their reading are in [../../../EVALUATION.md](../../../EVALUATION.md).

Evaluation only: like the other v3 text, this is Claude-written and an
exception to the data rule in `model/DATA_MANIFEST.md`, for the owner to
confirm. Never use it for training.
