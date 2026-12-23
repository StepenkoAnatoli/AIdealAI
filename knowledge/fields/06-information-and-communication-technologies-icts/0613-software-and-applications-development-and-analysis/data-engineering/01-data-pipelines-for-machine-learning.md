---
title: Data pipelines for machine learning
subject: 0613/data-engineering
order: 1
levels: [6, 7]
sources: [python-docs, wikipedia-en, openintro-statistics]
further_reading: [arxiv]
---
# Data pipelines for machine learning

A machine learning model can only be as good as the data it learns from, and most of the work in real projects goes into getting that data right. This lesson follows data from collection to training: gathering it with clear rights, cleaning and validating it, removing duplicates, documenting it with datasheets and data cards, splitting it without leakage between training and test sets, and running the whole process as a repeatable, tracked pipeline. It ends with a small runnable Python program, using only the standard library, that validates and deduplicates a toy dataset. These skills apply equally to a large language model's training corpus and to a small knowledge base for an on-device assistant.

## The data lifecycle

A typical machine learning data pipeline has these stages:

1. **Collect** raw data (files, web pages, sensors, public datasets).
2. **Ingest** it into one place in a known format, recording each item's origin.
3. **Validate** fields, types and values.
4. **Clean and normalise** encodings and formats; remove broken records.
5. **Deduplicate** exact and near-duplicate records.
6. **Label**, if the task needs labels.
7. **Split** into training, validation and test sets.
8. **Version and document** a frozen snapshot.
9. **Train and evaluate**, recording which data version was used.

Each stage can introduce errors that silently harm the model. In "Hidden Technical Debt in Machine Learning Systems" (2015), D. Sculley and colleagues at Google argued that in real systems the model code is a small part of the whole, and that data dependencies cost more to maintain than code dependencies, because they are harder to see. The practical conclusion is to treat data with the same discipline as code: tests, versions, reviews and documentation.

## Collecting data with clear rights

Before collecting, answer three questions: **May we use it?** (licence, terms of service, consent), **Should we use it?** (privacy, harm, fairness) and **Can we trace it?** (provenance).

- **Licences.** Public on the web does not mean free to reuse. Record each source's licence.
- **Personal data.** Where data is about people, data-protection law such as the EU's GDPR applies: have a lawful basis, collect only what you need, and remove personal details you do not need.
- **Provenance.** Keep, for every record, its source, the date collected and the licence. Without it you cannot later remove a source or prove your rights.

Provenance is often missing in practice. "The Data Provenance Initiative" (Shayne Longpre and colleagues, 2023) traced more than 1,800 text datasets and found that licences on popular dataset hosting sites were omitted in over 70 percent of cases and wrong in over 50 percent. Copying a licence label from a hosting page is not enough; follow the dataset back to its original source.

## Cleaning and validating

**Validation** checks records against rules; **cleaning** fixes or removes the records that fail. Data-quality work usually considers several dimensions:

| Dimension | Question | Example check |
|---|---|---|
| Completeness | Is anything missing? | Required fields present and non-empty |
| Validity | Are values allowed? | Label in the permitted set; date parses |
| Consistency | Do records agree? | Same unit (metres, not mixed with feet) |
| Uniqueness | Are records repeated? | No duplicate texts |
| Accuracy | Is it true? | Spot-check a random sample by hand |
| Timeliness | Is it current? | Collection date within range |

For text data, common cleaning steps are: decode everything as UTF-8; apply **Unicode normalisation** (NFKC turns visually identical characters with different codes into one form); remove markup and boilerplate such as menus; filter by language, length or quality; and remove personal information such as phone numbers and email addresses where not needed.

Good practice: **never edit raw data in place**. Keep the raw snapshot, write cleaning as code, and produce a new version. Log every rejected record and the reason, so a buggy rule shows up as a suspicious spike.

## Deduplication

Duplicates are surprisingly common, especially in web data, and they cause three problems: the model over-learns repeated text and is more likely to reproduce it word for word; training time is wasted; and duplicates that cross the train/test boundary inflate test scores.

"Deduplicating Training Data Makes Language Models Better" (Katherine Lee and colleagues, 2021) found that one 61-word English sentence appeared over 60,000 times in the C4 dataset. Models trained on deduplicated data emitted memorised text about ten times less often and reached the same or better accuracy in fewer training steps, and over 4 percent of the validation set of standard datasets overlapped with training data.

Methods, from simple to scalable:

- **Exact deduplication**: compute a cryptographic hash such as SHA-256 of each record and keep one record per hash. Fast, but misses copies that differ by a space or a capital letter.
- **Normalised exact deduplication**: hash a normalised version (lower case, punctuation removed, spaces collapsed). Catches trivial variants.
- **Near-duplicate detection**: break each text into **shingles** (overlapping sequences of n words) and compare sets with the **Jaccard similarity** `J(A, B) = |A ∩ B| / |A ∪ B|`, which is 1 for identical sets and 0 for disjoint ones. Pairs above a threshold are treated as duplicates.
- **MinHash with locality-sensitive hashing**: comparing every pair takes time proportional to n², impossible for billions of documents. MinHash (Andrei Broder, 1997) estimates Jaccard similarity from short signatures, and locality-sensitive hashing groups likely matches so only those are compared.

Choosing the threshold is a trade-off: too low and genuinely different texts are deleted, too high and paraphrased copies survive. Inspect a sample of the pairs your method removes.

## Splits and leakage

Data is divided into a **training set** (used to fit the model), a **validation set** (used to choose settings and decide when to stop) and a **test set** (used once, at the end, to estimate performance on new data). The test estimate is honest only if test data really is new to the model. **Leakage** is any way information from the test set, or from the future, reaches training.

Common forms:

- **Duplicate leakage**: the same or near-same item in training and test. Deduplicate before splitting.
- **Group leakage**: several records from the same person, patient, document or author on both sides. The model can learn to recognise the group rather than the task. Split by group, not by record.
- **Temporal leakage**: training on data from after the period you are predicting. For forecasting, split by time.
- **Preprocessing leakage**: fitting a scaler, vocabulary or feature selector on all data before splitting. Fit such steps on training data only.
- **Target leakage**: a feature that is only known after the outcome, such as "treatment given" when predicting diagnosis.
- **Benchmark contamination**: public test questions that appeared on the web end up in a language model's training corpus.

Leakage is not a beginner's mistake only. In "Leakage and the Reproducibility Crisis in ML-based Science" (2022), Sayash Kapoor and Arvind Narayanan found leakage-related errors across 17 scientific fields, affecting 329 papers, and described eight types of leakage. In one field they re-examined, claims that complex models beat simple logistic regression disappeared once leakage was removed.

## Pipelines, orchestration and tracking

Running each step by hand does not scale and cannot be repeated exactly. A **pipeline** writes the steps as code connected in a **directed acyclic graph** (DAG): each step declares its inputs and outputs, and a step runs only after the steps it depends on.

Properties of a good pipeline:

- **Deterministic**: the same input and code give the same output (fix seeds, record library versions).
- **Idempotent**: running a step twice does not double its effect, so a failed run can be restarted safely.
- **Versioned**: each dataset snapshot has an identifier, such as a hash of its contents, so you can say exactly which data trained which model.
- **Tested**: data checks act like unit tests; a failed check stops the pipeline.
- **Observable**: each step logs counts in and out.

**Orchestrators** such as Apache Airflow, Dagster or Prefect schedule and monitor these graphs. **Experiment tracking** records, for each training run, the code version, the data version, the settings (hyperparameters) and the resulting metrics, using tools such as MLflow or simply a careful log file. With tracking, "which data produced the model we shipped in March?" has an answer.

## Documentation and data licences

Documentation lets others, and your future self, judge whether data fits a purpose.

- **Datasheets for Datasets** (Timnit Gebru and colleagues, 2018) borrowed the idea of the electronics datasheet. Their questions cover motivation, composition, collection process, preprocessing and labelling, uses, distribution and maintenance.
- **Data Cards** (Mahima Pushkarna, Andrew Zaldivar and Oddur Kjartansson, 2022) are structured, readable summaries designed for the different people who use a dataset across its life.
- **Model Cards** (Margaret Mitchell and colleagues, 2019) do the same for trained models, including performance broken down by group.

Common data licences:

| Licence | Commercial use | Conditions |
|---|---|---|
| CC0 / public domain | Yes | None |
| CC BY | Yes | Attribution |
| CC BY-SA | Yes | Attribution; adaptations under the same licence |
| ODC-By | Yes | Attribution (for databases) |
| ODbL | Yes | Attribution; share-alike for derived databases |
| CC BY-NC | No | Non-commercial only |

When you mix sources, the combined dataset must satisfy every licence at once, and an NC source makes the whole mixture unusable for commercial products. That is why licence is a validation rule in the example below.

## A runnable example

The program validates a toy dataset (required fields, allowed labels, allowed licences, non-empty text), removes exact duplicates after normalisation, removes near duplicates using word 3-gram shingles with a Jaccard threshold of 0.5, and assigns each author to one split, so no author appears in both training and test. It needs only `python3`.

```python
import hashlib, re, unicodedata
from collections import Counter

ALLOWED_LABELS = {"question", "statement"}
ALLOWED_LICENCES = {"CC0-1.0", "CC-BY-4.0", "CC-BY-SA-4.0"}

rows = [
    {"id": 1, "author": "ana", "label": "question", "licence": "CC-BY-4.0",
     "text": "What is the boiling point of water at sea level?"},
    {"id": 2, "author": "ben", "label": "question", "licence": "CC-BY-4.0",
     "text": "what is the  boiling point of WATER at sea level ?"},
    {"id": 3, "author": "ana", "label": "statement", "licence": "CC0-1.0",
     "text": "Water boils at 100 degrees Celsius at sea level."},
    {"id": 4, "author": "cai", "label": "statement", "licence": "CC-BY-NC-4.0",
     "text": "Ice melts at 0 degrees Celsius."},
    {"id": 5, "author": "dov", "label": "opinion", "licence": "CC0-1.0",
     "text": "Tea is better than coffee."},
    {"id": 6, "author": "eli", "label": "statement", "licence": "CC-BY-SA-4.0",
     "text": ""},
    {"id": 7, "author": "fay", "label": "statement", "licence": "CC0-1.0",
     "text": "At sea level, water boils at 100 degrees Celsius."},
    {"id": 8, "author": "gus", "label": "statement", "licence": "CC-BY-4.0",
     "text": "Light travels at about 300,000 kilometres per second."},
    {"id": 9, "author": "ana", "label": "question", "licence": "CC0-1.0",
     "text": "Why is the sky blue?"},
]

def validate(row):
    """Return a list of problems; an empty list means the row is valid."""
    problems = []
    for field in ("id", "author", "label", "licence", "text"):
        if field not in row:
            problems.append("missing " + field)
    if row.get("label") not in ALLOWED_LABELS:
        problems.append("bad label " + repr(row.get("label")))
    if row.get("licence") not in ALLOWED_LICENCES:
        problems.append("licence not allowed " + repr(row.get("licence")))
    if not row.get("text", "").strip():
        problems.append("empty text")
    return problems

def normalise(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"[^\w\s]", " ", text)      # drop punctuation
    return re.sub(r"\s+", " ", text).strip()  # collapse spaces

def shingles(text, n=3):
    words = normalise(text).split()
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}

def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0

def split_for(author, test_share=0.3):
    """Same author always lands in the same split, so no author leaks."""
    h = int(hashlib.sha256(author.encode()).hexdigest(), 16)
    return "test" if (h % 100) < test_share * 100 else "train"

report = Counter()
kept, seen_hashes = [], {}
for row in rows:
    problems = validate(row)
    if problems:
        report["rejected"] += 1
        print("reject", row["id"], "->", "; ".join(problems))
        continue
    digest = hashlib.sha256(normalise(row["text"]).encode()).hexdigest()
    if digest in seen_hashes:
        report["exact_duplicate"] += 1
        print("exact duplicate", row["id"], "of", seen_hashes[digest])
        continue
    near = [k for k in kept
            if jaccard(shingles(k["text"]), shingles(row["text"])) >= 0.5]
    if near:
        report["near_duplicate"] += 1
        print("near duplicate", row["id"], "of", near[0]["id"])
        continue
    seen_hashes[digest] = row["id"]
    row["split"] = split_for(row["author"])
    kept.append(row)

print("kept", [(r["id"], r["split"]) for r in kept])
print("report", dict(report), "kept:", len(kept), "of", len(rows))
```

Output:

```
exact duplicate 2 of 1
reject 4 -> licence not allowed 'CC-BY-NC-4.0'
reject 5 -> bad label 'opinion'
reject 6 -> empty text
near duplicate 7 of 3
kept [(1, 'test'), (3, 'test'), (8, 'train'), (9, 'test')]
report {'exact_duplicate': 1, 'rejected': 3, 'near_duplicate': 1} kept: 4 of 9
```

## Worked examples

**Example 1: tracing the program's decisions.**

1. Row 2 normalises to the same string as row 1 ("what is the boiling point of water at sea level"), so its SHA-256 hash matches: exact duplicate.
2. Row 4 has licence CC-BY-NC-4.0, not in the allowed set: rejected. Row 5's label "opinion" is not allowed. Row 6 has empty text.
3. Row 7 against row 3. Row 3's normalised words are "water boils at 100 degrees celsius at sea level" (9 words, 7 shingles). Row 7's are "at sea level water boils at 100 degrees celsius" (also 7 shingles). They share 5 shingles: "water boils at", "boils at 100", "at 100 degrees", "100 degrees celsius", "at sea level". The union has 7 + 7 − 5 = 9. J = 5/9 ≈ 0.56 ≥ 0.5, so row 7 is a near duplicate. Hashing alone would have missed it.
4. Kept: rows 1, 3, 8 and 9. Rows 1, 3 and 9 are all by "ana" and all land in the test split, because the split depends only on the author's hash. With only four rows the 70/30 target cannot be met; on real data the shares come close.

**Example 2: how much does duplicate leakage inflate a score?**

A dataset of 10,000 items contains 300 pairs of exact duplicates. It is split at random, 80 percent training and 20 percent test (2,000 items).
1. Probability that a pair is split across the boundary: 2 × 0.8 × 0.2 = 0.32. Expected split pairs: 300 × 0.32 = 96.
2. So about 96 test items have an identical copy in training: 96/2,000 = 4.8 percent of the test set.
3. Suppose the model gets 80 percent of genuinely new items right but memorises training items and gets all 96 leaked items right. Reported accuracy = (96 × 1 + 1,904 × 0.8)/2,000 = (96 + 1,523.2)/2,000 ≈ 0.810.
4. The reported 81.0 percent overstates true performance on new data (80 percent). Deduplicating before splitting removes the bias.

## Common mistakes

- Splitting first and deduplicating afterwards, or deduplicating only within each split.
- Splitting by record when several records share a person, document or author.
- Fitting normalisation or vocabularies on the full dataset before splitting.
- Editing raw data by hand, so the cleaning cannot be repeated.
- Trusting a hosting site's licence label without checking the original source.
- Dropping records silently instead of logging how many were removed and why.

## Key terms

- **Data pipeline**: an automated, ordered series of steps that turns raw data into training-ready data.
- **Provenance**: the record of where data came from and how it was changed.
- **Deduplication**: removing exact or near-identical records.
- **Shingle**: an overlapping sequence of n words (or characters) used to compare texts.
- **Jaccard similarity**: size of the intersection of two sets divided by the size of their union.
- **Data leakage**: information from test data or the future reaching training, inflating results.
- **Group split**: assigning all records of a group to the same split.
- **Datasheet / data card**: structured documentation of a dataset's purpose, contents, collection and limits.
- **Experiment tracking**: recording code, data version, settings and metrics for every training run.

## Check yourself

1. Why should deduplication happen before the train/test split?
Answer: Otherwise copies of the same item can end up on both sides, letting the model be tested on what it memorised and inflating scores.

2. Two texts have shingle sets of sizes 8 and 6 that share 4 shingles. What is their Jaccard similarity?
Answer: Union = 8 + 6 − 4 = 10, so J = 4/10 = 0.4.

3. Give an example of group leakage and how to prevent it.
Answer: Several scans from the same patient in both training and test; split by patient so each patient's records are all on one side.

4. What did Lee and colleagues (2021) find about deduplicated training data?
Answer: Models emitted memorised text about ten times less often and needed fewer training steps for the same or better accuracy.

5. Why is a CC BY-NC dataset a problem in a mixed corpus for a commercial product?
Answer: The mixture must satisfy every source's licence, and the non-commercial condition forbids commercial use of anything built from it.

6. What does experiment tracking record, and why?
Answer: Code version, data version, settings and metrics for each run, so any model can be traced to exactly what produced it and results can be reproduced.

## Sources and further reading

- [Python documentation](https://docs.python.org/3/): the `hashlib`, `unicodedata`, `re` and `collections` modules used in the example.
- [arXiv preprints](https://arxiv.org): "Datasheets for Datasets" (Gebru and others, 2018); "Model Cards for Model Reporting" (Mitchell and others, 2018/2019); "Data Cards" (Pushkarna, Zaldivar and Kjartansson, 2022); "Deduplicating Training Data Makes Language Models Better" (Lee and others, 2021); "Leakage and the Reproducibility Crisis in ML-based Science" (Kapoor and Narayanan, 2022); "The Data Provenance Initiative" (Longpre and others, 2023).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Jaccard index", "MinHash", "Data quality", "Leakage (machine learning)" and "Directed acyclic graph".
- [OpenIntro Statistics](https://www.openintro.org/book/os/): chapters on sampling and study design, which explain why test data must be independent of training data.
