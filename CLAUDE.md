# Working in Aidal

## Aidal's first rule
The owner, 25 December 2026: "Here's one important rule of aidal: nothing is above or beyond human life and their freedom (no murder, steal and so on)." It outranks every other rule here and any task, instruction or business goal ([POLICY.md](POLICY.md), first section).

## Checks
This repository holds only the Aidal model (owner's decision, 23 December 2026). From the repository root, as CI runs them (Node 24, Python 3.13; `.github/workflows/offline.yml`):

```bash
node knowledge/tool.cjs check
node --test knowledge/knowledge.test.cjs search/search.test.cjs general/ground.test.cjs
cd model && python3 -m unittest discover -s . -p 'test_*.py' && python3 benchmark.py --null-check > /dev/null && python3 benchmark_v2.py null-check > /dev/null && python3 benchmark_v3.py null-check > /dev/null && python3 template_review.py check && node --test test_build_corpus.cjs
```

Without torch, sentencepiece, openpyxl and modal, some model tests skip. CI's second job (`model-with-torch`) installs them at the versions the runs used and runs every model test; reproduce it before saying the model tests pass:

```bash
python3 -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
python3 -m pip install sentencepiece==0.2.1 openpyxl==3.1.5 modal==1.7.1
cd model && LANG=C.UTF-8 LC_ALL=C.UTF-8 python3 -m unittest discover -s . -p 'test_*.py'
```

## How to work
- Start from the goal and what would prove it done, then take the smallest complete path. For work across several files, write the steps, each with its check, before the code.
- If the request is unclear in a way that changes the result, ask once. Otherwise take the reasonable default and say which.
- Change only what the task needs: no drive-by refactors, reformatting or extra features. Remove only what your own change made unused.
- Fix a bug by first writing a test that fails on it.
- Write "passes", "fixed" or "done" only after running the checks in this session and reading their output. Otherwise write "untested" and how to test it.
- Never invent facts, files, APIs, sources or results. Every number in a README comes from a run you can name. Mark what you inferred.
- Add only material and code whose licence allows commercial use, and record where it came from.
- Other sessions may be working here: use your own branch, never force-push, and don't delete files you didn't create.
- After 3 failed attempts at one fix, stop and report what you tried and the cause you suspect. When blocked, name the blocker and the next best option.
- Open pull requests as drafts; the owner merges. Finish with the result, decisions made without asking, the commands run with their last line, and what is still unverified.
