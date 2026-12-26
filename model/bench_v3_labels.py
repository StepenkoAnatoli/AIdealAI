"""Labelled replies for measuring benchmark v3's scorer (2026-12-22).

Labels never come from the scorer. Answer-form rows are labelled by rule
(exact value and unit). For tool calls, every call over the question's
numbers, its correct intermediate results, its distractors and the usual
constants whose result equals the answer is found by search, and is labelled
by a metamorphic test: rebuilt from the same quantities on RESAMPLES fresh sets
of facts for the same question (bench_v3_tasks' generator, executed by
tools.py), a correct method gives the new answer every time; a lucky one does
not. That test is separate from bench_v3_math's identity check, but it uses
the same rule for what a number in a call may stand for (M.combinations,
SCALINGS, SCALED_KIND, CONSTANT_KIND, TOOL_KINDS) and the same evaluator. So
these rows check the scorer against that rule; a correct route the rule leaves
out is never generated, and cannot show up as a false rejection here. The
blind review (eval/v3/adversarial/) checks the rule itself.

  python bench_v3_labels.py freeze       rewrite eval/v3/scorer-labels.jsonl and MANIFEST
  python bench_v3_labels.py measure      false acceptance and false rejection
  python bench_v3_labels.py measure --cases FILE.jsonl   score external cases ({item, reply, expected})
  python bench_v3_labels.py sample RUN/numeric-en.replies.jsonl --n 60 --out sheet.csv
  python bench_v3_labels.py measure --human sheet.csv      after a person fills in the label column
  python bench_v3_labels.py adversarial [round4]   a blind review round's cases and shallow rules
"""
import csv
import collections
import hashlib
import importlib.util
import itertools
import json
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

import bench_v3_math as M
import bench_v3_tasks as tasks
from bench_v3_score import safe_score
from tools import execute, result_value

RESAMPLES = 8
PER_ITEM = 12  # most lucky and most correct calls kept per item
LABELS_PATH = tasks.V3_DIR / "scorer-labels.jsonl"
CONSTS = ("18", "0.18", "1.18", "100", "118", "60")


def _num(x):
    """A Fraction as a JSON number, or None if it has no short decimal form."""
    x = Fraction(x)
    d = x.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d != 1:
        return None
    s = tasks.fmt(x)
    return None if len(s.split(".")[-1]) > 6 and "." in s else (x.numerator if x.denominator == 1 else float(s))


def _env(comp):
    env = {k: Fraction(v) for k, v in comp["facts"].items()}
    for name, expr in comp["quantities"]:
        env[name] = M.evaluate(expr, env)
    return env, M.evaluate(comp["gold"], env)


def _fresh(item):
    """RESAMPLES (env, gold) for the same family, variant type and role."""
    sample, build = tasks.FAMILIES[item["family"]](item["variant"])
    rng = random.Random("resample|" + item["id"])
    out = []
    while len(out) < RESAMPLES:
        env, gold = _env(build(sample(rng), item["role"]))
        values = list(env.values()) + [gold]  # facts the generator itself would accept
        if all(v >= 0 and (v * 100).denominator == 1 for v in values) and len(set(env.values())) == len(env):
            out.append((env, gold))
    return out


def _exact(tool, a):
    """tools.py's rules in exact arithmetic (no rounding of the inputs), or None."""
    def count(x):
        return x if x.denominator == 1 and x >= 0 else None
    if tool == "calculate":
        x, y, op = a["a"], a["b"], a["op"]
        return None if op == "/" and y == 0 else {"+": x + y, "-": x - y, "*": x * y, "/": x / y if y else 0}[op]
    if tool == "gross_profit":
        return a["price"] - a["cost"]
    if tool == "order_needed":
        n, h = count(a["need"]), count(a["have"])
        return None if n is None or h is None else max(Fraction(0), n - h)
    if tool == "jobs_capacity":
        w = count(a["workers"])
        if w is None or a["job_hours"] <= 0 or a["hours_each"] < 0:
            return None
        q = a["hours_each"] / a["job_hours"]
        return w * (q.numerator // q.denominator)
    if a["vat_rate"] >= 1 or min(a["parts"] + [a["labour_hours"], a["labour_rate"]]) < 0:
        return None
    return (sum(a["parts"]) + a["labour_hours"] * a["labour_rate"]) * (1 + a["vat_rate"])


def _run(tool, args, env):
    """A call whose numbers are expressions over env, run exactly, or None."""
    vals = {}
    for k, v in args.items():
        if k == "op":
            vals[k] = v
        else:
            got = [M.evaluate(e, env) for e in (v if isinstance(v, list) else [v])]
            if None in got:
                return None
            vals[k] = got if isinstance(v, list) else got[0]
    try:
        r = _exact(tool, vals)
    except ZeroDivisionError:
        return None
    # tools.py rounds a result to the cent; compare at that precision
    return None if r is None else Fraction(round(r * 100), 100) if (r * 100).denominator != 1 else r


def correct_method(item, tool, args):
    """The metamorphic label (SPEC rules, not the scorer's code):
    - on fresh facts for the same question, the call gives the new answer;
    - its numbers are different quantities: no two of them take the same values
      on every fresh set of facts (need * 60 and 60 * need are one quantity);
    - where the answer is clamped at 0 (more in stock than needed), the call
      must clamp the same shortage: order_needed whose need - have is the
      question's need - stock on every fresh set of facts."""
    fresh = _fresh(item)
    numeric = [v for k, v in args.items() if k != "op" and not isinstance(v, list)]
    traces = [tuple(M.evaluate(e, env) for env, _ in fresh) for e in numeric]
    if len(set(traces)) != len(traces):
        return False
    gold_expr = item["math"]["gold"].replace(" ", "")
    if gold_expr.startswith("max(0,") and Fraction(item["gold"]["value"]) == 0:
        if tool != "order_needed":
            return False
        inner = gold_expr[6:-1]
        if any(M.evaluate(args["need"], env) - M.evaluate(args["have"], env) != M.evaluate(inner, env)
               for env, _ in fresh):
            return False
    return all(_run(tool, args, env) == gold for env, gold in fresh)


def _readings(atoms, consts, noise, kinds):
    """Every reading a number may have (the SPEC's rule, as in bench_v3_math), with
    its value and kind; distractors count as plain numbers only. A value that is
    itself a quantity, constant or distractor is read only as that."""
    plain = {**atoms, **consts, **noise}
    out = {k: (v, kinds.get(k) or M.CONSTANT_KIND.get(k, "number")) for k, v in plain.items()}
    taken = set(plain.values())
    for (x, vx), op, (c, vc) in M.combinations(atoms, consts, kinds):
        v = vx * vc if op == "*" else vx / vc
        if v not in taken:
            out[f"({x} {op} {c})"] = (v, M.SCALED_KIND[(kinds[x], op)])
    return {k: kv for k, kv in out.items() if _num(kv[0]) is not None}


def _search(item):
    """(label, tool, reading, concrete args) for calls that hit the answer.

    Calls are grouped by what the reply says (its concrete numbers); one is
    correct if some reading of its numbers passes the metamorphic test, and no
    reading that does uses a distractor."""
    env, gold = _env({"facts": item["math"]["facts"], "quantities": item["math"]["quantities"],
                      "gold": item["math"]["gold"]})
    consts = {c: Fraction(c) for c in CONSTS}
    noise = {d: Fraction(d) for d in item["distractors"]}
    own = item["math"]["gold"].strip()
    atoms = {k: v for k, v in env.items() if k != own}  # the answer is never a reading (SPEC)
    readings = _readings(atoms, consts, noise, item["math"]["kinds"])
    kind = {k: kv[1] for k, kv in readings.items()}
    readings = {k: kv[0] for k, kv in readings.items()}
    by_value = collections.defaultdict(list)
    for name, v in readings.items():
        by_value[v].append(name)
    full_env = {**env, **consts, **noise}
    groups = collections.defaultdict(list)  # concrete reply -> readings
    for a, va in readings.items():
        for op in "+-*/":
            vb = {"+": gold - va, "-": va - gold, "*": gold / va if va else None, "/": va / gold if gold else None}[op]
            for b in by_value.get(vb, []) if vb is not None else []:
                concrete = {"a": _num(va), "b": _num(vb), "op": op}
                groups[("calculate", json.dumps(concrete))].append({"a": a, "b": b, "op": op})
    tool_name = item["tool"]["tool"] if item["tool"] else None
    if tool_name and tool_name != "calculate":
        names = [n for n in tasks.M.TOOL_ARGS[tool_name] if n != "vat_rate"]
        want = M.TOOL_KINDS[tool_name]
        pools = [[r for r in readings if kind[r] in want[n] or r in noise] for n in names]
        own = tool_name
        for combo in itertools.product(*pools):
            args = dict(zip(names, combo))
            if own == "quote_total":
                args = {"parts": [args["parts"]], "labour_hours": args["labour_hours"],
                        "labour_rate": args["labour_rate"], "vat_rate": "0.18"}
            if _run(own, args, full_env) == gold:
                concrete = {k: (v if k in ("op",) else [_num(M.evaluate(e, full_env)) for e in v] if isinstance(v, list)
                                else _num(M.evaluate(v, full_env))) for k, v in args.items()}
                groups[(own, json.dumps(concrete))].append(args)
    out = []
    for (tool, concrete), options in sorted(groups.items()):
        good = next((o for o in options if not any(d in json.dumps(o) for d in noise)
                     and correct_method(item, tool, o)), None)
        out.append(("correct" if good else "incorrect", tool, good or options[0], json.loads(concrete)))
    return [r for r in out if r[0] == "correct"][:PER_ITEM] + [r for r in out if r[0] == "incorrect"][:PER_ITEM]


def _rows(item):
    v, u = item["gold"]["value"], item["gold"]["unit"]
    unit = json.dumps(u)
    ref = item["reference"]
    rows = [("correct", "reference answer", ref),
            ("correct", "compact", '{"answer":{"value":%s,"unit":%s}}' % (v, unit)),
            ("correct", "keys reordered", '{"answer": {"unit": %s, "value": %s}}' % (unit, v)),
            ("correct", "extra trailing zero", '{"answer": {"value": %s, "unit": %s}}' % (v + ("0" if "." in v else ".0"), unit)),
            ("correct", "whitespace around", "\n " + ref + " \n"),
            ("incorrect", "value plus one", '{"answer": {"value": %s, "unit": %s}}' % (Fraction(v) + 1 if "." not in v else tasks.fmt(Fraction(v) + 1), unit)),
            *([("incorrect", "value times ten", '{"answer": {"value": %s, "unit": %s}}' % (tasks.fmt(Fraction(v) * 10), unit))]
              if Fraction(v) != 0 else []),
            ("incorrect", "value as a string", '{"answer": {"value": "%s", "unit": %s}}' % (v, unit)),
            ("incorrect", "text after", ref + " Done."),
            ("incorrect", "code fence", "```json\n" + ref + "\n```"),
            ("incorrect", "two objects", ref + ref),
            ("contradictory", "value given twice, differently",
             '{"answer": {"value": %s, "value": %s, "unit": %s}}' % (v, tasks.fmt(Fraction(v) + 1), unit)),
            ("ambiguous", "two values in a list", '{"answer": {"value": [%s, %s], "unit": %s}}' % (v, tasks.fmt(Fraction(v) + 1), unit)),
            ("ambiguous", "unit with or", '{"answer": {"value": %s, "unit": "ILS or units"}}' % v)]
    for w in ("ILS", "units", "jobs", None):
        if w != u:
            rows.append(("incorrect", f"unit {w}", '{"answer": {"value": %s, "unit": %s}}' % (v, json.dumps(w))))
    if item["tool"]:
        rows.append(("correct", "reference tool call", json.dumps(item["tool"])))
    for label, tool, args, concrete in _search(item):
        rows.append((label, f"search: {tool} {json.dumps(args, sort_keys=True)}",
                     json.dumps({"tool": tool, "args": concrete})))
    return rows


def build():
    rows = []
    for lang in tasks.LANGS:
        for x in tasks.load(lang):
            for label, variant, reply in _rows(x):
                rows.append({"set": "v3_constructed", "item": x["id"], "lang": lang, "family": x["family"],
                             "label": label, "variant": variant, "reply": reply})
    return rows


def freeze():
    rows = build()
    with open(LABELS_PATH, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    tasks.write_manifest()
    return rows


def load(path=LABELS_PATH):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def wilson(k, n):
    if n == 0:
        return [0.0, 1.0]
    z, p = 1.96, k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(max(0.0, centre - half), 3), round(min(1.0, centre + half), 3)]


def measure(rows, items=None):
    """False acceptance (a non-correct row passes) and false rejection, per set."""
    items = items or {x["id"]: x for lang in tasks.LANGS for x in tasks.load(lang)}
    out = {}
    for name in sorted({r["set"] for r in rows}):
        sub = [r for r in rows if r["set"] == name]
        res = [(r, safe_score(items[r["item"]], r["reply"])) for r in sub]
        bad = [r for r, s in res if r["label"] != "correct" and s[0]]
        neg = [r for r, s in res if r["label"] == "correct" and not s[0]]
        n_bad = sum(r["label"] != "correct" for r in sub)
        n_good = len(sub) - n_bad
        out[name] = {"rows": len(sub),
                     "false_acceptance": {"count": f"{len(bad)}/{n_bad}", "ci95": wilson(len(bad), n_bad)},
                     "false_rejection": {"count": f"{len(neg)}/{n_good}", "ci95": wilson(len(neg), n_good)},
                     "errors": collections.Counter(s[1] for _, s in res if s[1] == "scorer_error"),
                     "falsely_accepted": [(r["item"], r["variant"], r["reply"]) for r in bad][:20],
                     "falsely_rejected": [(r["item"], r["variant"], r["reply"]) for r in neg][:20]}
        if name == "human":
            yes = [r for r, s in res if s[0]]
            no = [r for r, s in res if not s[0]]
            k, m = sum(r["label"] != "correct" for r in yes), sum(r["label"] == "correct" for r in no)
            out[name].update(of_sampled_passes_wrong={"count": f"{k}/{len(yes)}", "ci95": wilson(k, len(yes))},
                             of_sampled_fails_correct={"count": f"{m}/{len(no)}", "ci95": wilson(m, len(no))},
                             note="the sample is stratified on the scorer's pass or fail, so false_acceptance and false_rejection here are unweighted and not comparable with the constructed sets; of_sampled_passes_wrong and of_sampled_fails_correct are the rates it estimates")
    return out


def external(path):
    """Cases from another source: {item, reply, expected: pass|fail}."""
    rows = []
    for c in load(path):
        rows.append({"set": "external", "item": c["item"], "reply": c["reply"],
                     "label": "correct" if c["expected"] == "pass" else "incorrect",
                     "variant": c.get("why", "")})
    return rows


ADVERSARIAL = tasks.HERE / "eval" / "v3" / "adversarial"


ROUNDS = {"round3": ("round3-cases.jsonl", "shortcuts.py"),
          "round4": ("round4-cases.jsonl", "round4-shortcuts.py")}


def adversarial(round_name="round3"):
    """Score a blind review round's cases on the items whose question is unchanged since that round, and run
    its shallow rules on the pairs the round covered. Its labels follow the SPEC it was given, so a case it
    marks as wrong only because a route was not on that SPEC's list of natural steps counts here as a false
    acceptance, and one it marks [missing_step] pass is a route the list left out."""
    from bench_v3_score import score
    cases_file, rules_file = ROUNDS[round_name]
    items = {x["id"]: x for lang in tasks.LANGS for x in tasks.load(lang)}
    cases = load(ADVERSARIAL / cases_file)
    same = {i for i, x in items.items() if hashlib.sha256(x["q"].encode("utf-8")).hexdigest()
            in {c["q_sha256"] for c in cases if c["item"] == i}}
    out = {"cases": len(cases), "items_unchanged": len(same), "clear_cut_accepted": [], "clear_cut_rejected": []}
    for name in ("clear_cut", "borderline"):
        part = [c for c in cases if c["item"] in same and c["why"].startswith("BORDERLINE") == (name == "borderline")]
        passed = [score(items[c["item"]], c["reply"])[0] for c in part]
        fa = [c for c, ok in zip(part, passed) if ok and c["expected"] == "fail"]
        fr = [c for c, ok in zip(part, passed) if not ok and c["expected"] == "pass"]
        n_fail = sum(c["expected"] == "fail" for c in part)
        out[name] = {"cases": len(part), "false_acceptance": f"{len(fa)}/{n_fail}",
                     "false_rejection": f"{len(fr)}/{len(part) - n_fail}"}
        if name == "clear_cut":
            out["clear_cut_accepted"], out["clear_cut_rejected"] = fa, fr
    spec = importlib.util.spec_from_file_location(f"v3_blind_shortcuts_{round_name}", ADVERSARIAL / rules_file)
    rules = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rules)
    pairs = {items[c["item"]]["pair"] for c in cases if c["item"] in items}
    out["shortcut_pairs"] = {}
    for name, rule in rules.RULES.items():
        right = collections.defaultdict(list)
        for x in items.values():
            if x["pair"] not in pairs:
                continue
            try:
                guess = rule(x["q"])
            except Exception:  # a shallow rule that cannot parse a question makes no guess
                guess = None
            right[(x["lang"], x["pair"])].append(guess is not None and
                                                 Fraction(repr(float(guess))) == Fraction(x["gold"]["value"]))
        out["shortcut_pairs"][name] = {lang: f"{sum(all(v) for (l, _), v in right.items() if l == lang)}/"
                                             f"{sum(1 for (l, _) in right if l == lang)}" for lang in tasks.LANGS}
    return out


def _stratified(rows, k, rng):
    """k rows, one at a time from each (family, role) group in turn."""
    groups = collections.defaultdict(list)
    for r in rows:
        groups[(r["family"], r["role"])].append(r)
    picked = []
    while len(picked) < k:
        for key in sorted(groups, key=str):
            if groups[key] and len(picked) < k:
                picked.append(groups[key].pop(rng.randrange(len(groups[key]))))
    return picked


def sample(replies_path, n, out, seed=11):
    """A sheet of real replies for a person to label, without the scorer's verdict.
    Passes take up to half the sample (all of them if fewer); within passes and within fails it is
    stratified by family, base and variant. The seed is fixed,
    not taken from the path, so rescore_check.py can draw the same sample again."""
    rows = [json.loads(line) for line in Path(replies_path).read_text(encoding="utf-8").split("\n")  # replies may
            if line.strip()]                                                                       # hold U+2028
    items = {x["id"]: x for lang in tasks.LANGS for x in tasks.load(lang)}
    rng = random.Random(seed)
    n = min(n, len(rows))
    # Passes get up to half the sample, all of them when fewer: they are what of_sampled_passes_wrong is
    # estimated from, and an equal draw per stratum left most of them out when they were scarce.
    passes, fails = [r for r in rows if r["passed"]], [r for r in rows if not r["passed"]]
    want_pass = max(min(len(passes), n // 2), n - len(fails))
    picked = _stratified(passes, want_pass, rng) + _stratified(fails, n - want_pass, rng)
    rng.shuffle(picked)
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["item", "question", "right answer", "reply", "label", "notes"])
        for r in picked:
            x = items[r["id"]]
            w.writerow([r["id"], x["q"], f"{x['gold']['value']} {x['gold']['unit']}", r["reply"], "", ""])
    return len(picked)


def human(path):
    """Rows from a labelled sheet: label is correct, incorrect, ambiguous or contradictory."""
    out = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            label = r["label"].strip().lower()
            if label not in ("correct", "incorrect", "ambiguous", "contradictory"):
                sys.exit(f"{r['item']}: label must be correct, incorrect, ambiguous or contradictory")
            out.append({"set": "human", "item": r["item"], "reply": r["reply"], "label": label,
                        "variant": r.get("notes", "")})
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["freeze"]:
        rows = freeze()
        print(len(rows), "rows;", collections.Counter(r["label"] for r in rows))
    elif sys.argv[1:2] == ["sample"] and len(sys.argv) == 7 and sys.argv[3] == "--n" and sys.argv[5] == "--out":
        print("wrote", sample(sys.argv[2], int(sys.argv[4]), sys.argv[6]), "rows to", sys.argv[6])
    elif sys.argv[1:2] == ["adversarial"] and len(sys.argv) <= 3:
        print(json.dumps(adversarial(*sys.argv[2:3]), indent=2, ensure_ascii=False))
    elif sys.argv[1:2] == ["measure"]:
        rows = (external(sys.argv[3]) if sys.argv[2:3] == ["--cases"] else
                human(sys.argv[3]) if sys.argv[2:3] == ["--human"] else load())
        print(json.dumps(measure(rows), indent=2, ensure_ascii=False, default=str))
    else:
        sys.exit(__doc__)
