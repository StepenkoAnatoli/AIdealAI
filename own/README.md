# own/: an early recurrent-network experiment (not the Aidal model)

> An earlier experiment, not the Aidal model. The Aidal model is the TinyLM in `model/` ([POLICY.md](../POLICY.md)).

A two-layer recurrent network trained from random weights. No Qwen, llama.cpp, or other pretrained checkpoint is loaded. The saved file is `model.pt` (1,228,402 parameters, hidden size 256, vocabulary built only from this training text).

The fictional-world idea is unchanged: four policies, invented residents, and no authority over real people. The same network also practices ordinary help: how to start a hard choice, what a decision note should contain, yes/no comparisons, and when to say it does not know.

## What was measured

Training loss fell from 3.53 to 0.16 over 8 epochs, with no skipped steps. On held-out text the checkpoint before the short correction pass scored:

| Check | Result |
| --- | ---: |
| Held-out five-year policy choices | 31/40 |
| Yes/no comparisons of numbers above 15 | 9/16 |
| Near-paraphrase skills, including refusals | 3/10 |
| New goal wording (`adapter/fresh.tsv`) | 47/120 |
| Multi-digit sums and products outside the practice range | 0/30 |

A short correction pass then updated the saved weights so direct questions about arithmetic skill do not claim a calculator. On the first 20 held-out policy prompts after that pass, 13 answers were the lowest-burden policy. Several misses answered "education" anyway.

These are not the published Qwen adapter numbers. On the same 120 fresh goal lines, the word reader previously scored 83/120 and the Qwen adapter 105/120.

## Ask it

From the repository root, with PyTorch installed:

```sh
python3 own/curriculum.py
python3 own/train.py
python3 own/chat.py "How do I start a difficult decision?"
```

`curriculum.py` rebuilds `train.jsonl` and `test.jsonl` from `android/adapter/train5.tsv`, `android/dialogue/train.tsv`, `own/ballots.tsv`, and the original prompts in `curriculum.py`. Eval goal files are excluded. `ballots.tsv` is produced by `android/test/DumpOutlook.java`.

## Limits

It repeats answers it has practiced and often misses a reworded question. It does not do multi-digit arithmetic, even when an answer looks like an equation. It is not a replacement for the phone models.
