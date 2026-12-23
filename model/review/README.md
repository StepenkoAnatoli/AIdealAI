# Reviewing the benchmark text

`templates.csv` lists every English and Hebrew string Claude wrote for the
business benchmarks, side by side. None of it is used for training. Reviewing
it here checks its wording. Held-out benchmark text (every v2 and v3 string, and
v1's eval templates and names) never becomes trainable, whatever its review says;
other text stays out of training until a person approves it here.
`template_review.py`'s `approved_for_training()` is the gate.

## How to review: one language at a time

The texts are split by language, so an English reviewer and a Hebrew reviewer
can work separately:

| File | Rows | Shows |
| --- | ---: | --- |
| `en.csv` | 344 | every English text, including the answer rules and grader guidance |
| `he.csv` | 278 | every Hebrew text, with the English beside it for reference |

Each row says what kind of text it is and where it is used. It also explains
every `{placeholder}` and shows a real `example`: the text as it appears,
filled in, in a frozen benchmark item.

Spreadsheet copies with a status drop-down, editable columns in yellow and a
right-to-left Hebrew sheet:

```sh
python model/template_review.py xlsx model/build/review   # writes review-en.xlsx and review-he.xlsx
```

In each row, fill in `status` (`approved` or `needs_change`; `pending` means
not reviewed), `reviewer`, `date` (YYYY-MM-DD), and `corrected` or `notes`
for a change. Keep every `{placeholder}` in a correction. Then bring the
returned file back and fold it into `templates.csv`:

```sh
python model/template_review.py import review-he.xlsx --lang he   # or a .csv; then merges
python model/template_review.py check
```

A row of `templates.csv` is approved only when every language it has is
approved, and needs a change when either language does. A returned row whose
text has changed since it was sent out is skipped and listed.

## templates.csv is the merged record, not a place to review

`merge` writes `templates.csv` from the language sheets. An approval typed
there directly does not count: `check` reports it, and the training gate
(`approved_for_training`) re-derives each row from the language sheets. It
accepts a row only if the English and, where it has one, the Hebrew sheet
approve its current text with a named reviewer and a real date (YYYY-MM-DD),
and `templates.csv` holds exactly what `merge` writes from them. A CSV file
cannot prove which program wrote it; who approved what is recorded by the
language sheets' Git history. A reviewer name is self-declared, not
authenticated; it must contain a Latin or Hebrew letter or a digit. A
Hebrew review counts only against the English it was shown
(`english_for_reference`); a returned sheet whose English differs is skipped.

## What happens with corrections

Benchmarks v1 and v2 are frozen, so their results stay comparable. Corrected
text goes into the next benchmark version, which needs a new frozen file, a new
version name and fresh baseline runs. Rows marked `training templates` would
also need approval before any training run used them.
