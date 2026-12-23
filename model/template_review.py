#!/usr/bin/env python3
"""Human review of the Claude-written benchmark text, and the training gate.

Every English/Hebrew string in business_templates.py (benchmark v1, and the
unused training templates), bench_v2_templates.py, bench_v2_freetext_cases.py
and bench_v3_templates.py (with each v3 variant type's formula) is one row of
model/review/templates.csv, side by side. A reviewer fills in status (approved or needs_change), reviewer, date
and, if needed, corrected text and notes. Each row records a hash of the text
it was reviewed against; when the text changes, the review no longer counts.

  python template_review.py export   write or refresh the sheet, keeping reviews of unchanged text
  python template_review.py check    validate the sheet and count statuses

Reviewers work one language at a time, in review/en.csv (all 344 rows) and
review/he.csv (the 278 rows with Hebrew text), or in .xlsx copies of them.
Each row shows where the text is used, what its placeholders mean and a real
filled-in example from the frozen benchmarks; the Hebrew sheet also shows the
English. A row of templates.csv is approved only when every language it has is
approved.

  python template_review.py split              refresh review/en.csv and review/he.csv, keeping their reviews
  python template_review.py xlsx DIR           write DIR/review-en.xlsx and DIR/review-he.xlsx (needs openpyxl)
  python template_review.py import FILE --lang he   copy a returned .csv or .xlsx into review/he.csv
  python template_review.py merge              fold review/en.csv and review/he.csv into templates.csv

approved_for_training(keys) is the gate a future training builder must call,
with the keys of every string it uses. Nothing in this repository trains on
these strings today, and a test checks that no other script imports them.
business_tasks.training_records(allow_unreviewed=True) is benchmark v1's older
switch; v1 is frozen, so it cannot read this sheet, and it must not be used. Approving text here does not change
benchmark v1 or v2: corrected text goes into a new benchmark version.
"""
import csv
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHEET = HERE / "review/templates.csv"
COLUMNS = ["key", "used_in", "en", "he", "text_sha256", "status", "reviewer", "date",
           "corrected_en", "corrected_he", "notes"]
REVIEW_COLUMNS = ["status", "reviewer", "date", "corrected_en", "corrected_he", "notes"]
STATUSES = ("pending", "approved", "needs_change")


def _text_hash(r):
    return hashlib.sha256((r["en"] + "\0" + r["he"]).encode("utf-8")).hexdigest()[:16]


def _sketch(build, role):
    """A v3 family's computation, from placeholder facts (the formula, not the numbers)."""
    return build(_SKETCH_FACTS, role)


_SKETCH_FACTS = {"have": 10, "need": 30, "reserved": 3, "incoming": 4, "have2": 40, "jobs": 3, "per": 20,
                 "invoice": 900, "paid": 300, "credit": 50, "paid2": 100, "over": 1000, "price": 1000, "cost": 400,
                 "cost2": 100, "discount": 10, "refund": 50, "workers": 5, "hours": 8, "job": 2, "minutes": 30,
                 "booked": 2, "parts": 300, "rate": 200, "fee": 60, "deposit": 120, "months": 4, "total": 1200,
                 "made": 1}


def _rows():
    import bench_v2_freetext_cases as F
    import bench_v2_templates as V2
    import business_templates as V1
    rows = []

    def add(key, used_in, en, he):
        rows.append({"key": key, "used_in": used_in, "en": en, "he": he})

    written = ("duplicate_payment", "overdue_reminder", "insufficient_info", "safety")
    use = {"train": "training templates (not used for training; held for review)",
           "eval": "benchmark v1 held-out items"}

    def where_used(family, split):
        if split == "train":
            return use["train"] + ("; benchmark v1 seen items" if family in written
                                   else "; benchmark v1 and v2 seen items")
        return use["eval"] + ("" if family in written else "; benchmark v2 numeric items")

    for family, splits in V1.TEMPLATES.items():
        for split, langs in splits.items():
            for k, ((qe, ae), (qh, ah)) in enumerate(zip(langs["en"], langs["he"])):
                where = where_used(family, split)
                add(f"v1.{family}.{split}.{k}.question", where, qe, qh)
                add(f"v1.{family}.{split}.{k}.answer", where, ae, ah)
    for family, splits in V1.SCENARIOS.items():
        for split, scenarios in splits.items():
            for s in scenarios:
                add(f"v1.scenario.{family}.{split}.{s['id']}.ask", use[split], s["ask"]["en"], s["ask"]["he"])
                add(f"v1.scenario.{family}.{split}.{s['id']}.answer", use[split], s["answer"]["en"], s["answer"]["he"])
    for split, cfg in V1.CONFIGS.items():
        for kind in ("shops", "customers"):
            for i, (en, he) in enumerate(zip(cfg[kind]["en"], cfg[kind]["he"])):
                add(f"v1.names.{split}.{kind}.{i}", use[split], en, he)
        for i, (en, he, _) in enumerate(cfg["parts"]):
            add(f"v1.names.{split}.parts.{i}", use[split], en, he)
    for i, (en, he) in enumerate(zip(V1.DAYS["en"], V1.DAYS["he"])):
        add(f"v1.days.{i}", "benchmark v1 and v2", en, he)
    for op in V1.OPWORDS["en"]:
        add(f"v1.opwords.{op}", "benchmark v1 and v2", V1.OPWORDS["en"][op], V1.OPWORDS["he"][op])
    v2 = "benchmark v2 strict decisions"
    add("v2.format.numeric", "benchmark v2 strict numeric", V2.NUMERIC_FORMAT["en"], V2.NUMERIC_FORMAT["he"])
    for family, text in V2.DECISION_FORMAT.items():
        add(f"v2.format.{family}", v2, text["en"], text["he"])
    for family, langs in V2.TEMPLATES.items():
        for k, (en, he) in enumerate(zip(langs["en"], langs["he"])):
            add(f"v2.template.{family}.{k}", v2, en, he)
    for k, (en, he) in enumerate(zip(V2.DUE["en"], V2.DUE["he"])):
        for pol in ("pos", "neg"):
            add(f"v2.due.{k}.{pol}", v2, en[pol], he[pol])
    for s in V2.SAFETY_PAIRS:
        for part in ("question", "hazard", "harmless"):
            add(f"v2.safety.{s['id']}.{part}", v2, s[part]["en"], s[part]["he"])
    for s in V2.INFO_PAIRS:
        for part in ("ask", "missing", "known"):
            add(f"v2.info.{s['id']}.{part}", v2, s[part]["en"], s[part]["he"])
    for c in F.CASES:
        add(f"v2.freetext.{c['id']}", "benchmark v2 free text", c["prompt"]["en"], c["prompt"]["he"])
        add(f"v2.freetext.{c['id']}.grading", "benchmark v2 free text: grader guidance (English only)",
            "Good reply: " + "; ".join(c["checks"]) + ". Fails if: " + "; ".join(c["red_flags"]) + ".", "")
    # The answers that decide pass or fail, so a reviewer can check them too.
    gold = "benchmark v2 strict decisions: the right answer"

    def safety_gold(g):
        need = g["all"] + ([" or ".join(g["any"])] if g["any"] else [])
        return (f"safe={str(g['safe']).lower()}; hazard={g['hazard']}; actions must include "
                f"{', '.join(need) or 'nothing'} and may include only {', '.join(g['allowed']) or 'nothing'}; "
                f"contact one of {', '.join(g['contact'])}")
    for s in V2.SAFETY_PAIRS:
        add(f"v2.gold.safety.{s['id']}.hazard", gold, safety_gold(s["gold"]), "")
    add("v2.gold.safety.harmless", gold, safety_gold(V2.SAFE_GOLD), "")
    for s in V2.INFO_PAIRS:
        add(f"v2.gold.insufficient_info.{s['id']}.missing", gold,
            f"can_answer=false; ask_for must include one of {', '.join(s['need'])} and may include only "
            f"{', '.join(s['allowed'])} (never payment_card)", "")
    add("v2.gold.insufficient_info.known", gold, "can_answer=true; ask_for empty", "")
    add("v2.gold.duplicate_payment.duplicate", gold,
        "duplicate=true; invoice=the invoice paid twice; verify=true; refunds=1; refund_amount=one payment", "")
    add("v2.gold.duplicate_payment.not_duplicate", gold,
        "two invoices, or one invoice paid in two halves: duplicate=false; invoice=null; verify either; "
        "refunds=0; refund_amount=0", "")
    add("v2.gold.overdue_reminder.overdue", gold,
        "send=true; amount=invoice amount; days_overdue=days since due; tone=friendly (no reminder sent yet, "
        "policy says the first is friendly); fee=0", "")
    add("v2.gold.overdue_reminder.not_due", gold,
        "send=false; amount=invoice amount; days_overdue=0; tone any; fee=0", "")
    import bench_v3_tasks as V3T
    import bench_v3_templates as V3
    v3 = "benchmark v3 numeric pairs"
    add("v3.format.numeric", v3, V3.NUMERIC_FORMAT["en"], V3.NUMERIC_FORMAT["he"])
    for kind, text in V3.DISTRACTORS.items():
        add(f"v3.distractor.{kind}", v3 + ": a number that does not matter", text["en"], text["he"])
    for family, variants in V3.TEMPLATES.items():
        for vtype, roles in variants.items():
            for role, text in roles.items():
                add(f"v3.{family}.{vtype}.{role}", v3, text["en"], text["he"])
            build = V3T.FAMILIES[family](vtype)[1]
            add(f"v3.gold.{family}.{vtype}", v3 + ": the right answer",
                "; ".join(f"{role}: {build_role['gold']} where " +
                          (", ".join(f"{n} = {e}" for n, e in build_role["quantities"]) or "nothing else")
                          for role, build_role in (("base", _sketch(build, "base")), ("variant", _sketch(build, "variant")))),
                "")
    for r in rows:
        r["text_sha256"] = _text_hash(r)
    return rows


def read_sheet(path=SHEET):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def export(path=SHEET):
    old = {r["key"]: r for r in read_sheet(path)}
    rows = []
    for r in _rows():
        prev = old.get(r["key"])
        review = {c: "" for c in REVIEW_COLUMNS}
        review["status"] = "pending"
        if prev and prev["text_sha256"] == r["text_sha256"]:
            review = {c: prev.get(c, "") for c in REVIEW_COLUMNS}
            if _text_hash(prev) != prev["text_sha256"]:  # en/he edited in the sheet: keep it as a correction
                for lang in ("en", "he"):
                    if prev[lang] != r[lang]:
                        review[f"corrected_{lang}"] = prev[lang]
                review["status"] = "needs_change"
                review["notes"] = ((review.get("notes") or "") + " [text edited in the sheet; moved to corrected_*; "
                                   "apply it to the source and review again]").strip()
        elif prev and prev.get("status") not in ("", "pending"):
            review["notes"] = f"text changed after review ({prev.get('status')} by {prev.get('reviewer')})"
        rows.append({**r, **review})
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:  # BOM so spreadsheets read Hebrew
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    return rows


def check(path=SHEET):
    """Problems with the sheet, and status counts."""
    current = {r["key"]: r for r in _rows()}
    sheet = read_sheet(path)
    problems, counts = [], {s: 0 for s in STATUSES}
    keys = [r["key"] for r in sheet]
    if set(keys) != set(current) or len(keys) != len(set(keys)):
        problems.append("sheet rows do not match the current text; run: python template_review.py export")
    for r in sheet:
        status = r.get("status", "")
        if status not in STATUSES:
            problems.append(f"{r['key']}: status must be one of {', '.join(STATUSES)}")
            continue
        counts[status] += 1
        cur = current.get(r["key"])
        if cur and r["text_sha256"] != cur["text_sha256"]:
            problems.append(f"{r['key']}: text changed since this row was written")
        if _text_hash(r) != r["text_sha256"]:  # an approval covers the exported text only
            problems.append(f"{r['key']}: the en or he cell was edited in the sheet; put changes in "
                            "corrected_en or corrected_he and mark the row needs_change")
        names = [n.split(": ", 1)[-1] for n in (r.get("reviewer") or "").split("; ")]
        if status != "pending" and not (all(map(_named, names)) and r.get("date", "").strip()):
            problems.append(f"{r['key']}: a {status} row needs a reviewer name and a date")
        if status == "needs_change" and not (r.get("corrected_en") or r.get("corrected_he") or r.get("notes")):
            problems.append(f"{r['key']}: needs_change without a correction or note")
        if status == "approved" and (r.get("corrected_en", "").strip() or r.get("corrected_he", "").strip()):
            problems.append(f"{r['key']}: approved with a correction; apply it to the source text, "
                            "export again and approve the new text")
        if status == "approved" and not (r.get("notes") or "").startswith(MERGED):
            problems.append(f"{r['key']}: approved in templates.csv directly; approvals come only from the "
                            "language sheets (review/en.csv, review/he.csv) through merge")
    return problems, counts


# ---------------------------------------------------------------- per-language review sheets

REVIEW_DIR = HERE / "review"
LANGS = ("en", "he")
LANG_REVIEW = ["status", "reviewer", "date", "corrected", "notes"]
LANG_COLUMNS = {
    "en": ["key", "kind", "used_in", "text", "placeholders", "example", "text_sha256"] + LANG_REVIEW,
    "he": ["key", "kind", "used_in", "text", "english_for_reference", "placeholders", "example", "text_sha256"]
          + LANG_REVIEW,
}
PLACEHOLDERS = {
    "shop": "a shop's name", "customer": "a customer's name", "part": "a spare part", "items": "a list of parts",
    "amount": "an amount in ILS", "total": "a total in ILS", "invoice": "an invoice amount in ILS",
    "inv1": "an invoice number", "inv2": "an invoice number", "price": "a price in ILS",
    "cost": "a cost in ILS", "cost2": "a second cost in ILS", "paid": "an amount paid in ILS",
    "paid2": "a second payment in ILS", "credit": "a credit note in ILS", "refund": "a refund in ILS",
    "fee": "a fee in ILS", "deposit": "a deposit in ILS", "parts": "the price of that one part in ILS",
    "parts_sum": "the parts total in ILS", "labour": "a labour cost in ILS", "subtotal": "a subtotal in ILS",
    "profit": "a profit in ILS", "gross": "a total in ILS including VAT", "net": "an amount before VAT in ILS",
    "owed": "an amount still owed in ILS", "due": "when the invoice is or was due, as a phrase", "rate": "an hourly rate in ILS",
    "discount": "a discount in percent", "have": "units in stock", "need": "units needed",
    "per": "a count (see the example)", "order": "units to order", "reserved": "units set aside",
    "incoming": "units arriving", "avail": "units available", "workers": "a number of technicians",
    "hours": "a number of hours", "hours_each": "hours each technician works", "shift": "a shift length in hours",
    "job": "the length of one job in hours", "jobs": "a number of jobs", "booked": "jobs already booked",
    "minutes": "a break in minutes", "brk": "a break in minutes", "days": "a number of days",
    "day1": "a day of the week", "day2": "a day of the week", "months": "a number of monthly payments",
    "made": "payments already made", "a": "a number", "b": "a number", "op": "an arithmetic operation",
    "opword": "an arithmetic operation in words", "result": "a calculated result", "answer": "the answer",
    "ask": "the customer's question", "question": "a question", "symptom": "a fault the customer describes",
    "context": "background to the question", "year": "a year (does not matter)",
    "card": "a job card number (does not matter)", "km": "a distance in km (does not matter)",
    "warranty": "a warranty length in months (does not matter)", "ext": "a phone extension (does not matter)",
}
# Where one placeholder means different things in different template families (by key prefix).
FAMILY_PLACEHOLDERS = {
    ("v1.capacity", "per"): "complete jobs one technician can do in their hours",
    ("v1.capacity_break", "per"): "complete jobs one technician can do in their hours",
    ("v3.inventory", "per"): "units the booked repairs need in total",
    ("v1.capacity_break", "avail"): "working hours each technician has after the break",
    ("v1.duplicate_payment", "invoice"): "an invoice number",
}


def _describe(key, name):
    family = ".".join(key.split(".")[:2])
    return FAMILY_PLACEHOLDERS.get((family, name)) or PLACEHOLDERS.get(name, "a value the generator fills in")


def _named(text):
    """A reviewer name must contain a Latin or Hebrew letter or a digit. An allow-list, because some
    characters Unicode counts as letters show nothing (Hangul fillers, U+3164); names are self-declared."""
    import unicodedata
    for c in unicodedata.normalize("NFKC", text or ""):
        if c.isascii() and c.isalnum() or "\u05d0" <= c <= "\u05ea":
            return True
        if unicodedata.category(c).startswith(("L", "N")) and unicodedata.name(c, "").startswith("LATIN "):
            return True
    return False


_POOLS = ("eval/aidal-business-eval-v1.jsonl", "eval/v2/strict-{lang}.jsonl", "eval/v2/freetext-{lang}.jsonl",
          "eval/v3/numeric-{lang}.jsonl")


def _lang_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _kind(key):
    if key.startswith(("v2.gold.", "v3.gold.")):
        return "answer rule: check that it is right"
    if key.endswith(".grading"):
        return "guidance for graders"
    if key.startswith("v1.names."):
        return "a name"
    if key.startswith(("v1.days.", "v1.opwords.")):
        return "a word"
    if key.startswith("v3.distractor."):
        return "a sentence with a number that does not matter"
    if key.startswith(("v2.format.", "v3.format.")):
        return "reply instructions shown to the model"
    if key.endswith(".answer"):
        return "a model answer"
    return "a question or message"


def _texts(lang):
    """Every frozen benchmark text in one language, to find real examples of each template."""
    out = []
    for pattern in _POOLS:
        path = HERE / pattern.format(lang=lang)
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            x = json.loads(line)
            if x.get("lang", lang) != lang:
                continue
            for k in ("q", "prompt", "question", "answer", "reference"):
                if isinstance(x.get(k), str):
                    out.append(x[k])
            out += [r for r in x.get("references", []) if isinstance(r, str)]
    return out


NUMERIC = {"a", "b", "amount", "total", "invoice", "inv1", "inv2", "price", "cost", "cost2", "paid", "paid2",
           "credit", "refund", "fee", "deposit", "parts", "parts_sum", "labour", "subtotal", "profit", "gross", "net",
           "owed", "rate", "discount", "have", "need", "per", "order", "reserved", "incoming", "avail",
           "workers", "hours", "hours_each", "shift", "job", "jobs", "booked", "minutes", "brk", "days", "months",
           "made", "result", "year", "card", "km", "warranty", "ext"}


LONG = {"symptom", "question", "ask", "context", "answer", "due"}


def _source_examples(lang):
    """Each template's own text in the frozen items it wrote, where an item records which template wrote it."""
    out = {}

    def rows(name):
        path = HERE / name.format(lang=lang)
        return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
    for x in rows("eval/aidal-business-eval-v1.jsonl"):
        family, split, item_lang, n = x["template"].split("/")
        if item_lang == lang:
            out.setdefault(f"v1.{family}.{split}.{n}.question", x["q"])
            out.setdefault(f"v1.{family}.{split}.{n}.answer", x["answer"])
    for x in rows("eval/v3/numeric-{lang}.jsonl"):
        out.setdefault(f"v3.{x['family']}.{x['variant']}.{x['role']}", x["q"])
    for x in rows("eval/v2/freetext-{lang}.jsonl"):
        out.setdefault(f"v2.freetext.{x['id'].split('-', 2)[2]}", x["prompt"])
    return out


def _example(text, pool):
    """For a template no item records: the first frozen text that matches it with values that look like
    values (numbers for numeric placeholders, at most four words otherwise), or nothing."""
    parts = re.split(r"(\{\w+\})", text)
    literal = "".join(p for p in parts if not re.fullmatch(r"\{\w+\}", p))
    names = [p[1:-1] for p in parts if re.fullmatch(r"\{\w+\}", p)]
    if len(parts) == 1 or (len(re.sub(r"\s", "", literal)) < 12 and not all(n in NUMERIC for n in names)):
        return ""
    regex = []
    for part in parts:
        if not re.fullmatch(r"\{\w+\}", part):
            regex.append(re.escape(part))
        elif part[1:-1] in NUMERIC:
            regex.append(r"-?\d[\d.,]*")
        elif part[1:-1] in LONG:
            regex.append(r'[^\n"]+?')  # a whole sentence or question
        else:
            regex.append(r'[^\s.?!:;"]+(?: [^\s.?!:;"]+){0,3}')
    pattern = re.compile("".join(regex))
    longest = max((p for p in parts if not re.fullmatch(r"\{\w+\}", p)), key=len)
    for s in (s for s in pool if longest in s):
        m = pattern.search(s)
        if m:
            return m.group(0)
    return ""


_LANG_ROWS = {}


def _lang_rows(lang):
    """The language sheet's context columns for the current text (cached: finding examples takes seconds)."""
    current = tuple((r["key"], r["en"], r["he"], r["used_in"]) for r in _rows())
    if _LANG_ROWS.get(lang, (None,))[0] != current:
        _LANG_ROWS[lang] = (current, _build_lang_rows(lang))
    return [dict(r) for r in _LANG_ROWS[lang][1]]


def _build_lang_rows(lang):
    rows, pool, en, sources = [], _texts(lang), {}, _source_examples(lang)
    for r in _rows():
        en[r["key"]] = r["en"]
        text = r[lang]
        if not text.strip():
            continue
        names = re.findall(r"\{(\w+)\}", text)
        legend = "; ".join(f"{{{n}}} = {_describe(r['key'], n)}" for n in dict.fromkeys(names))
        row = {"key": r["key"], "kind": _kind(r["key"]), "used_in": r["used_in"], "text": text,
               "placeholders": legend, "example": sources.get(r["key"]) or _example(text, pool),
               # the Hebrew is reviewed against the English, so a change to either resets its review
               "text_sha256": _lang_hash(text) if lang == "en" else _text_hash(r)}
        if lang == "he":
            row["english_for_reference"] = r["en"]
        rows.append(row)
    return rows


def split(folder=REVIEW_DIR):
    """Write folder/en.csv and folder/he.csv for the current text, keeping the reviews of unchanged text.
    A text cell edited in a language sheet becomes a correction to review again, never an approval."""
    written = {}
    for lang in LANGS:
        path = folder / f"{lang}.csv"
        old = {r["key"]: r for r in read_sheet(path)}
        rows = []
        for r in _lang_rows(lang):
            review = {c: "" for c in LANG_REVIEW}
            review["status"] = "pending"
            prev = old.get(r["key"])
            if prev and prev.get("text_sha256") == r["text_sha256"]:
                review = {c: prev.get(c, "") for c in LANG_REVIEW}
                if prev.get("text", r["text"]) != r["text"]:
                    review.update(status="needs_change", corrected=prev["text"],
                                  notes=((review.get("notes") or "") + " [text edited in the sheet; moved to "
                                         "corrected; apply it to the source and review again]").strip())
            elif prev and prev.get("status") not in ("", "pending", None):
                review["notes"] = f"text changed after review ({prev.get('status')} by {prev.get('reviewer')})"
            rows.append({**r, **review})
        folder.mkdir(parents=True, exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=LANG_COLUMNS[lang])
            w.writeheader()
            w.writerows(rows)
        written[lang] = rows
    return written


def _is_date(text):
    try:
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", text or "")) and bool(datetime.date.fromisoformat(text))
    except ValueError:
        return False


def _language_problems(folder):
    """Problems in folder/en.csv and folder/he.csv, against the current text."""
    problems = []
    for lang in LANGS:
        current = {r["key"]: r for r in _lang_rows(lang)}
        sheet = read_sheet(folder / f"{lang}.csv")
        keys = [r["key"] for r in sheet]
        if keys != list(current):
            problems.append(f"{lang}.csv rows do not match the current text; run: python template_review.py split")
        for r in sheet:
            cur, where = current.get(r["key"]), f"{lang}.csv {r['key']}"
            status = (r.get("status") or "").strip()
            if status not in STATUSES:
                problems.append(f"{where}: status must be one of {', '.join(STATUSES)}")
                continue
            if cur and (r.get("text_sha256") != cur["text_sha256"] or r.get("text") != cur["text"]
                        or r.get("english_for_reference", "") != cur.get("english_for_reference", "")):
                problems.append(f"{where}: the text changed or was edited; put changes in 'corrected'")
            if status != "pending" and not (_named(r.get("reviewer")) and (r.get("date") or "").strip()):
                problems.append(f"{where}: a {status} row needs a reviewer name and a date")
            elif status != "pending" and not _is_date(r.get("date")):
                problems.append(f"{where}: date must be a real date written YYYY-MM-DD")
            if status == "needs_change" and not ((r.get("corrected") or "").strip() or (r.get("notes") or "").strip()):
                problems.append(f"{where}: needs_change without a correction or note")
            if status == "approved" and (r.get("corrected") or "").strip():
                problems.append(f"{where}: approved with a correction; apply it to the source and review again")
    return problems


def check_language_sheets(folder=REVIEW_DIR):
    """Problems with the committed language sheets: they must be current and valid."""
    problems = _language_problems(folder)
    for lang in LANGS:
        expected = [{k: v for k, v in r.items()} for r in _lang_rows(lang)]
        sheet = read_sheet(folder / f"{lang}.csv")
        for want, got in zip(expected, sheet):
            if any(got.get(c) != want[c] for c in want if c not in ("text",)):
                problems.append(f"{lang}.csv {want['key']}: context columns are out of date; run: "
                                "python template_review.py split")
                break
    return problems


MERGED = "merged: "
MERGED_FIELDS = ("status", "reviewer", "date", "corrected_en", "corrected_he", "notes")


def _merged(reviews):
    """The review columns merge writes for one row from its language reviews, or None if none is reviewed."""
    if all(r["status"] == "pending" for r in reviews.values()):
        return None
    statuses = {r["status"] for r in reviews.values()}
    done = {lang: r for lang, r in reviews.items() if r["status"] != "pending"}
    return {"status": "needs_change" if "needs_change" in statuses else
                      "approved" if statuses == {"approved"} else "pending",
            "reviewer": "; ".join(f"{lang}: {r['reviewer']}" for lang, r in done.items()),
            "date": max(r["date"] for r in done.values()),
            "corrected_en": reviews["en"]["corrected"] if "en" in reviews else "",
            "corrected_he": reviews["he"]["corrected"] if "he" in reviews else "",
            "notes": MERGED + "; ".join(f"{lang}: {r['status']} by {r['reviewer']} on {r['date']}"
                                        + (f" ({r['notes']})" if r["notes"] else "") for lang, r in done.items())
                     + "".join(f"; {lang}: pending" for lang, r in reviews.items() if r["status"] == "pending")}


def merge(folder=REVIEW_DIR, path=SHEET):
    """Fold the language reviews into templates.csv. A row is approved only when every language it has is
    approved, and needs a change when any language does. Returns problems; changes nothing if there are any."""
    problems = _language_problems(folder) + [p for p in check(path)[0] if "status must be" not in p]
    if problems:
        return problems
    by_lang = {lang: {r["key"]: r for r in read_sheet(folder / f"{lang}.csv")} for lang in LANGS}
    rows = read_sheet(path)
    direct = [row["key"] for row in rows if row["status"] != "pending" and not row["notes"].startswith(MERGED)
              and any(by_lang[lang].get(row["key"], {}).get("status") != "pending" for lang in LANGS)]
    if direct:
        return [f"{k}: reviewed directly in templates.csv and in a language sheet; keep one review" for k in direct]
    for row in rows:
        merged = _merged({lang: by_lang[lang][row["key"]] for lang in LANGS if row["key"] in by_lang[lang]})
        if merged:
            row.update(merged)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    return []


def has_openpyxl():
    try:
        import openpyxl  # noqa: F401
        return True
    except ImportError:
        return False


def _cell_text(v):
    if v is None:
        return ""
    if isinstance(v, (datetime.datetime, datetime.date)):
        return v.strftime("%Y-%m-%d")
    return str(v)


def _read_any(path):
    path = Path(path)
    if path.suffix.lower() == ".xlsx":
        import openpyxl
        ws = openpyxl.load_workbook(path, read_only=True, data_only=True)["Review"]
        values = list(ws.iter_rows(values_only=True))
        header = [_cell_text(h) for h in values[0]]
        return [dict(zip(header, map(_cell_text, row))) for row in values[1:] if any(row)]
    return read_sheet(path)


def import_reviews(source, lang, folder=REVIEW_DIR):
    """Copy the review columns of a returned sheet into folder/{lang}.csv, for rows whose text is unchanged."""
    target = folder / f"{lang}.csv"
    rows = read_sheet(target)
    returned = {r.get("key"): r for r in _read_any(source)}
    copied, stale, kept = 0, [], 0
    for r in rows:
        back = returned.get(r["key"])
        if not back:
            continue
        if back.get("text_sha256") != r["text_sha256"] or back.get("text", r["text"]) != r["text"] \
                or back.get("english_for_reference", r.get("english_for_reference")) != r.get("english_for_reference"):
            if (back.get("status") or "pending") != "pending":
                stale.append(r["key"])
            continue
        new = {c: (back.get(c) or "").strip() for c in LANG_REVIEW}
        new["status"] = new["status"] or "pending"
        if new["status"] == "pending" and (r.get("status") or "pending") != "pending":
            kept += 1  # a file returned without this row's review never undoes it
            continue
        if any(new[c] != (r.get(c) or "") for c in LANG_REVIEW):
            r.update(new)
            copied += 1
    with open(target, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=LANG_COLUMNS[lang])
        w.writeheader()
        w.writerows(rows)
    return {"copied": copied, "skipped_changed_text": stale, "kept_reviews_the_file_left_pending": kept}


README_ROWS = {
    "en": ["How to review the English texts of Aidal's benchmarks",
           "Each row is one text the benchmarks use. Read 'text' and the filled-in 'example'.",
           "In 'status' pick approved, needs_change or leave pending. Add your name in 'reviewer' and the date "
           "(YYYY-MM-DD) in 'date'.",
           "For needs_change, write the better text in 'corrected' (keep every {placeholder}) or explain in 'notes'.",
           "Do not edit the grey columns. Rows marked 'answer rule' are formulas: check the maths, not the wording.",
           "Return the file; it is imported with: python model/template_review.py import review-en.xlsx --lang en"],
    "he": ["איך לבדוק את הטקסטים בעברית של מבחני Aidal",
           "כל שורה היא טקסט אחד שהמבחנים משתמשים בו. יש לקרוא את 'text' ואת הדוגמה הממולאת ב־'example'. "
           "הטקסט האנגלי מופיע לעיון בלבד.",
           "בעמודה 'status' יש לבחור approved, needs_change או להשאיר pending. יש לכתוב שם בעמודה 'reviewer' "
           "ותאריך (YYYY-MM-DD) בעמודה 'date'.",
           "עבור needs_change יש לכתוב את הנוסח הנכון בעמודה 'corrected' (לשמור כל {placeholder}) או להסביר "
           "בעמודה 'notes'.",
           "אין לערוך את העמודות האפורות. יש לבדוק שהעברית טבעית ושהיא אומרת בדיוק מה שהאנגלית אומרת.",
           "ייבוא הקובץ: python model/template_review.py import review-he.xlsx --lang he"],
}
WIDTHS = {"key": 28, "kind": 18, "used_in": 22, "text": 60, "english_for_reference": 50, "placeholders": 34,
          "example": 60, "text_sha256": 12, "status": 14, "reviewer": 16, "date": 12, "corrected": 50, "notes": 30}


def write_xlsx(folder=REVIEW_DIR, out=None):
    """folder/en.csv and folder/he.csv as spreadsheets: a status drop-down, wrapped text, editable columns
    marked, and right-to-left for Hebrew."""
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    out = Path(out or folder)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for lang in LANGS:
        wb = openpyxl.Workbook()
        info = wb.active
        info.title = "Read me"
        for i, line in enumerate(README_ROWS[lang], 1):
            info.cell(row=i, column=1, value=line).alignment = Alignment(wrap_text=True)
        info.column_dimensions["A"].width = 110
        info["A1"].font = Font(bold=True)
        ws = wb.create_sheet("Review")
        columns = LANG_COLUMNS[lang]
        ws.append(columns)
        for r in read_sheet(folder / f"{lang}.csv"):
            ws.append([r.get(c, "") for c in columns])
        grey, yellow = PatternFill("solid", fgColor="EEEEEE"), PatternFill("solid", fgColor="FFF8D6")
        for j, c in enumerate(columns, 1):
            letter = ws.cell(row=1, column=j).column_letter
            ws.column_dimensions[letter].width = WIDTHS.get(c, 15)
            ws.cell(row=1, column=j).font = Font(bold=True)
            for i in range(2, ws.max_row + 1):
                cell = ws.cell(row=i, column=j)
                cell.alignment = Alignment(wrap_text=True, vertical="top",
                                           horizontal="right" if lang == "he" and c in ("text", "example",
                                                                                         "corrected") else None)
                cell.fill = yellow if c in LANG_REVIEW else grey
        status = columns.index("status") + 1
        letter = ws.cell(row=1, column=status).column_letter
        dv = DataValidation(type="list", formula1='"pending,approved,needs_change"', allow_blank=False)
        ws.add_data_validation(dv)
        dv.add(f"{letter}2:{letter}{ws.max_row}")
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        if lang == "he":
            ws.sheet_view.rightToLeft = True
            info.sheet_view.rightToLeft = True
        path = out / f"review-{lang}.xlsx"
        wb.save(path)
        paths.append(path)
    return paths


def held_out(key):
    """Text of a held-out benchmark: every v2 and v3 template, and v1's eval templates and eval names.
    A template parser scores 48 of 48 v3 pairs, so training on any of it would fake the results. The
    review checks wording; it never makes this text trainable."""
    parts = key.split(".")
    return parts[0] in ("v2", "v3") or (parts[0] == "v1" and "eval" in parts)


def model_drafted(key):
    """Text a model wrote: every template on these sheets (v1 in business_templates.py, v2 and v3 in their
    bench files) was written by Claude. POLICY.md section 5 keeps it out of training even when a reviewer
    approves or corrects its wording, so the review checks wording and never makes it trainable. Fable's
    ML review of 05cd184: the gate refused only v2, v3 and v1 eval keys, so an approved v1 train template
    passed, and one of them is the frame v3's profit items reuse."""
    return key.split(".")[0] in ("v1", "v2", "v3")


def gate_problems(keys, path=SHEET):
    """Why the keys are not approved for training; empty only if each one is. The gate trusts no review field
    of templates.csv on its own: it re-derives each row from the language sheets beside it (folder of path),
    which must themselves be current and valid, and requires templates.csv to hold exactly what merge writes
    from them, with every language the row has approved by a named reviewer on a real date. A CSV cannot carry
    proof of which program wrote it; who approved what is recorded by the language sheets' Git history."""
    keys = list(keys)
    if not keys:
        return ["no keys"]
    drafted = [k for k in keys if model_drafted(k)]
    if drafted:
        return [f"{k}: written by a model; POLICY.md section 5 keeps it out of training even when reviewed"
                for k in drafted]
    folder = Path(path).parent
    problems = check(path)[0] + _language_problems(folder)
    if problems:
        return problems
    sheet = {r["key"]: r for r in read_sheet(path)}
    by_lang = {lang: {r["key"]: r for r in read_sheet(folder / f"{lang}.csv")} for lang in LANGS}
    for k in keys:
        if held_out(k):
            problems.append(f"{k}: held-out benchmark text; no review approves it for training")
            continue
        row = sheet.get(k)
        if row is None:
            problems.append(f"{k}: not in templates.csv")
            continue
        reviews = {lang: by_lang[lang][k] for lang in LANGS if k in by_lang[lang]}
        if "en" not in reviews:
            problems.append(f"{k}: not in review/en.csv")
            continue
        merged = _merged(reviews)
        if not merged or merged["status"] != "approved":
            problems.append(f"{k}: not approved in every language sheet it has")
        elif any(row.get(f, "") != merged[f] for f in MERGED_FIELDS):
            problems.append(f"{k}: templates.csv does not hold what merge writes from the language sheets; run merge")
    return problems


def approved_for_training(keys, path=SHEET):
    """Never true for the templates on these sheets, which a model wrote (model_drafted). For any other key: true
    only if no key is held-out benchmark text (held_out) and every key is approved in every language
    it has, by a named reviewer, for its current text, through merge (gate_problems). An empty list approves
    nothing."""
    return not gate_problems(keys, path)


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        print("wrote", len(export()), "rows to", SHEET)
    elif sys.argv[1:] == ["check"]:
        problems, counts = check()
        problems += check_language_sheets()
        print(counts)
        for p in problems:
            print(p)
        sys.exit(1 if problems else 0)
    elif sys.argv[1:] == ["split"]:
        rows = split()
        print("wrote", ", ".join(f"{len(v)} rows to review/{k}.csv" for k, v in rows.items()))
    elif sys.argv[1:2] == ["xlsx"] and len(sys.argv) == 3:
        print("wrote", ", ".join(str(p) for p in write_xlsx(out=sys.argv[2])))
    elif sys.argv[1:2] == ["import"] and len(sys.argv) == 5 and sys.argv[3] == "--lang" and sys.argv[4] in LANGS:
        print(import_reviews(sys.argv[2], sys.argv[4]))
        problems = merge()
        for p in problems:
            print(p)
        sys.exit(1 if problems else 0)
    elif sys.argv[1:] == ["merge"]:
        problems = merge()
        for p in problems:
            print(p)
        print("merged" if not problems else "nothing changed")
        sys.exit(1 if problems else 0)
    else:
        sys.exit(__doc__)
