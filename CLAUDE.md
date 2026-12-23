# Working in AIdealAI

## Checks
From the repository root, as CI runs them (Node 24, Java 21):

```bash
bash android/test/check.sh
node knowledge/tool.cjs check
node --test knowledge/knowledge.test.cjs search/search.test.cjs
bash android/test/tools.sh
node test.cjs
node android/test_questions.cjs
node --test chat.test.cjs evals/evals.test.cjs general/ground.test.cjs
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
