# Hebrew grounding test set · December 2026

`golden-he.json` holds 300 Hebrew questions for checking whether Aidal finds the right
lesson in its English library, and whether it stays quiet when there is none.

**Status, 26 December 2026.** English comes first, so this set waits for the Hebrew phase. Use it for
development and comparison only. An AI assistant wrote the questions and they are public, so they cannot be
the final proof that Hebrew works. That needs new questions, written by a person and kept private. The
split called `final` below only means "not used to pick the cutoff".

**Two things are still open.** No multilingual embedder has been run on this set yet, and the
Hebrew has not been read by a native speaker. Both are described below.

## Why the first Hebrew set was not enough

[`BAKEOFF.md`](BAKEOFF.md) chose BGE-M3 on 17 Hebrew questions, all translations of English
ones. Two results there need care:

- **Hebrew Recall@5 was 0.76 (13 of 17), under the 0.80 gate** in
  [`research/DECISIONS.md`](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/DECISIONS.md) §6. With 17 questions the 95% interval
  runs from 0.53 to 0.90, so the point estimate failed but the population rate remains uncertain.
  `BAKEOFF.md` prints the same 13 of 17 as 0.77.
- **The 0.52 cutoff was chosen and scored on the same 13 gap questions**, 5 of them in Hebrew.
  A cutoff looks better on the questions that picked it than it will on new ones.

## What is in the set

| | Calibration | Final | Right behaviour |
| --- | ---: | ---: | --- |
| Covered: a lesson answers it | 50 | 150 | find an accepted lesson |
| Near gap: sounds like a library topic, no lesson | 20 | 30 | abstain |
| Far gap: live, personal or off-topic | 20 | 30 | abstain |

- The questions were written directly in Hebrew, in everyday phrasing, and none repeats a
  question from `golden.json`. `en` is a gloss for reviewers and is never the query.
- Each of the 188 lessons has at least one question.
- `lessons` lists every accepted lesson. `evidence` quotes the first one, and the test fails if
  that quote disappears from the library.
- Gap topics were checked by keyword and by search. One candidate, on Sunni and Shia Islam,
  turned out to be covered by the history lessons and was replaced.
- Cutoffs are chosen on `calibration`. Only `final` is reported. If you tune anything after
  looking at `final`, write new final questions.

## Measured on 2026-12-21

`node general/eval-he.cjs`, final split, 95% Wilson intervals in brackets:

| Method | Recall@1 | Recall@3 | Recall@5 | Gate 0.80 |
| --- | ---: | ---: | ---: | --- |
| BM25 | 0.09 (0.06-0.15) | 0.13 (0.08-0.19) | 0.13 (0.08-0.19) | not met |
| LSA | 0.10 (0.06-0.16) | 0.11 (0.07-0.17) | 0.12 (0.08-0.18) | not met |
| Hybrid, used when no embedder is set | 0.11 (0.07-0.17) | 0.12 (0.08-0.18) | 0.13 (0.08-0.19) | not met |

The few hits come from Latin words and numbers inside Hebrew questions, such as SQL or IPv6.
With no embedder, `ground.cjs` grounds 22 of 150 covered Hebrew questions and 1 of 60 gaps.

The same labels with the English glosses (`--field en`) test the labels rather than the Hebrew:

| Method | Recall@1 | Recall@5 |
| --- | ---: | ---: |
| BM25 | 0.74 (0.66-0.80) | 0.94 (0.89-0.97) |
| Hybrid | 0.71 (0.64-0.78) | 0.93 (0.88-0.96) |

The gap is consistent with a language barrier. Glosses can also echo lesson wording. This run also showed that **in
English, library search without an embedder grounds 59 of 60 gap questions in an unrelated lesson**. That is the
failure `README.md` reported on 3 questions, now on 60, and the reason the removed desktop chat kept it off by default. A BM25 cutoff picked on the calibration
glosses would abstain on 55 of 60 but would also drop 34 of 150 covered questions. Of the 116 retained, only 105 have an accepted top-three lesson above the cutoff.
Hybrid Recall@5 is 19/150 vs 140/150. Retrieval does not guarantee a correct answer.
Use fresh, native-reviewed questions for decisions after tuning. No app change.

## Not run

BGE-M3 and multilingual-e5-small were **not run**: the machine this was written on cannot
download from huggingface.co. The Hebrew scores in `BAKEOFF.md` are still the only ones for
those models. To run them on a computer that can:

```sh
npm install --no-save @huggingface/transformers@4
node general/eval-he.cjs --embed Xenova/bge-m3 --misses                # 569 MB download
node general/eval-he.cjs --embed Xenova/multilingual-e5-small --misses # 118 MB download
```

BGE-M3 took about 46 minutes to embed the library on the 6 GB computer in `BAKEOFF.md`. The
script reports the cutoff chosen on calibration and the earlier one from `BAKEOFF.md`, side by side.

## How to read a result

- **Gate:** Recall@5 of at least 0.80. With 150 questions a score of 0.77 has an interval of
  0.70 to 0.83, so the script says when the set cannot settle it. Near misses need more
  questions, not a second look at the same ones.
- **Abstention:** report near and far gaps separately. Near gaps are meant to be the harder half.
- **Useful grounding:** covered questions with a right lesson in the top 3 that itself clears the
  cutoff, because `ground.cjs` drops each lesson below it.

## Limits

- **The Hebrew needs a native speaker's check** for natural phrasing, spelling and gender. The
  questions, glosses and labels were written by an AI assistant.
- The writer had each lesson open, so covered questions may be easier than real ones. Questions
  from real users would be better evidence.
- Accepted lessons were chosen from the lesson, a search and a reading of likely alternatives,
  so a correct lesson may be missing. Read `--misses` before blaming a model.
- About one question per lesson shows overall quality, not quality for one subject.

## Check the set

```sh
node --test general/golden-he.test.cjs
```
