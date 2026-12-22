# Reviewing the benchmark text

`templates.csv` lists every English and Hebrew string Claude wrote for the
business benchmarks, side by side. None of it is used for training. It stays
out of training until a person approves it here; `template_review.py`'s
`approved_for_training()` is the gate.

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

## Reviewing in templates.csv directly

You can also open `templates.csv` in a spreadsheet (it is UTF-8 with a
byte-order mark, so Excel and Google Sheets show the Hebrew). For each row,
fill in:

| Column | What to write |
| --- | --- |
| `status` | `approved`, or `needs_change` |
| `reviewer` | your name |
| `date` | the review date, for example 2026-12-30 |
| `corrected_en`, `corrected_he` | the corrected text, if any; keep the `{placeholders}` |
| `notes` | anything else, required for `needs_change` without a correction |

Check in particular:

- **Hebrew:** natural, correct grammar and spelling, and no wording that
  assumes the customer's or the shop's gender. The Hebrew avoids gendered
  forms with impersonal infinitives, passives and "מאת {customer}".
- **Facts:** units (ש״ח, ILS), VAT, days, and that the safety advice is right
  for Israel.
- **Fairness:** a question must contain everything needed to answer it, and
  only one answer may be right.

Then run:

```sh
python model/template_review.py check
```

It reports rows whose text changed after they were reviewed. A change to the
text invalidates that row's review.

## What happens with corrections

Benchmarks v1 and v2 are frozen, so their results stay comparable. Corrected
text goes into the next benchmark version, which needs a new frozen file, a new
version name and fresh baseline runs. Rows marked `training templates` would
also need approval before any training run used them.
