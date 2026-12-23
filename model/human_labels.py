"""Scorer error on real replies, from the v2 label sample a person filled in.

bench_v2_labels.py is frozen with benchmark v2. Its measure --human reads the
sheet as plain UTF-8, so a sheet saved by Excel as "CSV UTF-8" (which adds a
byte-order mark) fails with KeyError 'item', and it reports only unweighted
false-acceptance and false-rejection rates. The sample takes the scorer's
passes and fails in turn, so those rates are not comparable with the
constructed sets'. This module reads either kind of sheet and adds the two
rates the stratified sample estimates, using the frozen v2 scorers unchanged.
(bench_v3_labels.py measure --human reports the same two rates for v3.)

  python3 model/human_labels.py v2 SHEET.csv --lang en
"""
import argparse
import csv
import json

import bench_v2_labels as L

NOTE = ("the sample is stratified on the scorer's pass or fail, so false_acceptance and false_rejection here are "
        "unweighted and not comparable with the constructed sets; of_sampled_passes_wrong and "
        "of_sampled_fails_correct are the rates it estimates")


def v2_rows(path, lang):
    """bench_v2_labels.human_rows, reading the sheet with or without a byte-order mark."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            label = (r.get("label") or "").strip()
            if label not in L.LABELS:
                raise ValueError(f"{r['item']}: label must be one of {', '.join(L.LABELS)}")
            rows.append({"set": "human_real", "item": r["item"], "lang": lang, "family": r["item"].split(":")[2],
                         "label": label, "variant": "real reply", "reply": r["reply"]})
    return rows


def stratified_rates(rows, passed):
    """Of the replies the scorer passed, how many a person marks not correct; of those it failed, how many a
    person marks correct. These are what a sample stratified on the scorer's verdict estimates."""
    yes = [r for r, p in zip(rows, passed) if p]
    no = [r for r, p in zip(rows, passed) if not p]
    k, m = sum(r["label"] != "correct" for r in yes), sum(r["label"] == "correct" for r in no)
    return {"of_sampled_passes_wrong": {"count": f"{k}/{len(yes)}", "ci95": L.wilson(k, len(yes))},
            "of_sampled_fails_correct": {"count": f"{m}/{len(no)}", "ci95": L.wilson(m, len(no))}}


def v2(path, lang):
    rows = v2_rows(path, lang)
    out = L.measure(rows)
    run = L._scorers()
    out["human_real"].update(stratified_rates(rows, [run(r) for r in rows]), note=NOTE)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    s = sub.add_parser("v2")
    s.add_argument("sheet")
    s.add_argument("--lang", required=True, choices=L.tasks.LANGS)
    args = ap.parse_args()
    print(json.dumps(v2(args.sheet, args.lang), indent=2, ensure_ascii=False, default=list))


if __name__ == "__main__":
    main()
