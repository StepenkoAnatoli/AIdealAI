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

approved_for_training(keys) is the gate a future training builder must call,
with the keys of every string it uses. Nothing in this repository trains on
these strings today, and a test checks that no other script imports them.
business_tasks.training_records(allow_unreviewed=True) is benchmark v1's older
switch; v1 is frozen, so it cannot read this sheet, and it must not be used. Approving text here does not change
benchmark v1 or v2: corrected text goes into a new benchmark version.
"""
import csv
import hashlib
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
        if status != "pending" and not (r.get("reviewer", "").strip() and r.get("date", "").strip()):
            problems.append(f"{r['key']}: a {status} row needs reviewer and date")
        if status == "needs_change" and not (r.get("corrected_en") or r.get("corrected_he") or r.get("notes")):
            problems.append(f"{r['key']}: needs_change without a correction or note")
        if status == "approved" and (r.get("corrected_en", "").strip() or r.get("corrected_he", "").strip()):
            problems.append(f"{r['key']}: approved with a correction; apply it to the source text, "
                            "export again and approve the new text")
    return problems, counts


def approved_for_training(keys, path=SHEET):
    """True only if every key is approved, by a named reviewer, for its current
    text, with no correction pending. An empty list approves nothing."""
    keys = list(keys)
    if not keys:
        return False
    problems, _ = check(path)
    if problems:
        return False
    sheet = {r["key"]: r for r in read_sheet(path)}
    return all(k in sheet and sheet[k]["status"] == "approved" for k in keys)


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        print("wrote", len(export()), "rows to", SHEET)
    elif sys.argv[1:] == ["check"]:
        problems, counts = check()
        print(counts)
        for p in problems:
            print(p)
        sys.exit(1 if problems else 0)
    else:
        sys.exit(__doc__)
