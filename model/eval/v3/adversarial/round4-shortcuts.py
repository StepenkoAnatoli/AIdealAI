"""Shortcut rules that try to score the v3 round-4 pairs without understanding the
question: keyword tricks, number positions and text-blind formulas.

Each rule_*(question) returns a number or None. RULES maps name -> function.
Run `python3 shortcuts.py` to print item and pair scores per language.
"""
import json
import math
import re
from fractions import Fraction as F

NUM = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)")


def nums(q):
    # Hebrew writes "ל־1.5" with a maqaf (U+05BE); the lookbehind allows it
    return [F(x) for x in re.findall(r"(\d+(?:\.\d+)?)", q)]


def family(q):
    if re.search(r"technician|טכנאי", q):
        return "capacity"
    if re.search(r"VAT|מע״מ", q):
        return "quote"
    if re.search(r"monthly payment|תשלומים חודשיים", q):
        return "instalments"
    if re.search(r"storeroom|במחסן", q):
        return "inventory"
    return None


def before(q, pattern):
    """the number right before a word pattern (allowing a unit/maqaf in between)."""
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:־)?\s*(?:" + pattern + ")", q)
    return F(m.group(1)) if m else None


def after(q, pattern):
    m = re.search(r"(?:" + pattern + r")\D{0,25}?(\d+(?:\.\d+)?)", q)
    return F(m.group(1)) if m else None


def _fl(x):
    return F(math.floor(x))


# --------------------------------------------------------------------------
# facts by keyword proximity (no understanding of the variant)
# --------------------------------------------------------------------------
def facts(q):
    fam = family(q)
    f = {"fam": fam}
    if fam == "inventory":
        f["have"] = before(q, r"units|יחידות")
        f["need"] = after(q, r"need|צריכים")
    elif fam == "capacity":
        f["workers"] = before(q, r"technicians|טכנאים")
        f["hours"] = before(q, r"hours today|שעות היום") or after(q, r"available for|זמין היום ל")
        f["job"] = before(q, r"uninterrupted|שעות רצופות")
    elif fam == "quote":
        f["hours"] = before(q, r"hours of labour|שעות עבודה")
        f["rate"] = before(q, r"ILS an hour|ש״ח לשעה")
        m = re.search(r"(?:at|ב־)\s*(\d+(?:\.\d+)?)\s*(?:ILS|ש״ח)(?!\s*(?:an hour|לשעה))", q)
        f["parts"] = F(m.group(1)) if m else None
    elif fam == "instalments":
        f["total"] = before(q, r"ILS and will pay|ש״ח משירה|ש״ח מ")
        if f["total"] is None:
            f["total"] = before(q, r"ILS|ש״ח")
        f["months"] = before(q, r"equal monthly|תשלומים חודשיים")
    return f


def base_formula(f):
    fam = f["fam"]
    try:
        if fam == "inventory":
            return max(F(0), f["need"] - f["have"])
        if fam == "capacity":
            return f["workers"] * _fl(f["hours"] / f["job"])
        if fam == "quote":
            return (f["parts"] + f["hours"] * f["rate"]) * F(118, 100)
        if fam == "instalments":
            return f["total"] / f["months"]
    except (TypeError, ZeroDivisionError):
        return None
    return None


# 1. text-blind beyond the family: always the family's base method
def rule_base_method(q):
    return base_formula(facts(q))


# 2. keyword-triggered adjustments on top of the base method
def rule_keywords(q):
    f = facts(q)
    fam = f["fam"]
    try:
        if fam == "inventory":
            r = after(q, r"units of [^,.]*, |ו־") if re.search(r"set aside|שמורות", q) else None
            if re.search(r"set aside|שמורות", q):
                r = before(q, r"of them set aside|מהן שמורות")
                return max(F(0), f["need"] - (f["have"] - r))
            return max(F(0), f["need"] - f["have"])
        if fam == "capacity":
            w, h, j = f["workers"], f["hours"], f["job"]
            brk = before(q, r"-minute break|דקות")
            if brk is not None and re.search(r"including|כולל", q):
                h = h - brk / 60
            per = _fl(h / j)
            if re.search(r"two technicians|שני טכנאים", q):
                return _fl(w / 2) * per
            if re.search(r"off sick|חולה", q):
                return (w - 1) * per
            booked = before(q, r"repairs of the same kind|תיקונים מאותו סוג")
            if booked is not None:
                return w * per - booked
            return w * per
        if fam == "quote":
            d = before(q, r"% discount|%\s*על העבודה")
            if d is None:
                d = after(q, r"בהנחה של")
            lab = f["hours"] * f["rate"] * ((100 - d) / 100 if d is not None else 1)
            return (f["parts"] + lab) * F(118, 100)
        if fam == "instalments":
            fee = before(q, r"ILS is added|ש״ח מתווספים")
            return (f["total"] + (fee or 0)) / f["months"]
    except (TypeError, ZeroDivisionError):
        return None
    return None


# 3. number positions only: the first numbers in the order the base template uses them
def rule_positions(q):
    fam = family(q)
    n = nums(q)
    try:
        if fam == "inventory":
            return max(F(0), n[-1] - n[0]) if len(n) == 2 else max(F(0), n[2 if len(n) > 3 else 1] - n[1])
        if fam == "capacity":
            w, h, j = n[0], n[1], n[2]
            return w * _fl(h / j)
        if fam == "quote":
            return (n[0] + n[1] * n[2]) * F(118, 100)
        if fam == "instalments":
            return n[0] / n[1]
    except (IndexError, ZeroDivisionError):
        return None
    return None


# 4. text-blind: any extra number in the question is a variant detail; guess its role
#    from its size alone (minutes > 30, small ints are reserved/booked, % < 50 is discount)
def rule_extra_number(q):
    f = facts(q)
    fam = f["fam"]
    known = [v for k, v in f.items() if k != "fam" and v is not None]
    extra = [x for x in nums(q) if x not in known and x not in (F(18),)]
    # drop obvious distractors by size (years, ids, km)
    extra = [x for x in extra if x < 300]
    base = base_formula(f)
    if base is None:
        return None
    try:
        if not extra:
            return base
        x = extra[-1]
        if fam == "inventory":
            return max(F(0), f["need"] - (f["have"] - x))
        if fam == "capacity":
            per = _fl((f["hours"] - x / 60) / f["job"]) if x >= 15 else _fl(f["hours"] / f["job"])
            return f["workers"] * per - (x if x < 15 else 0)
        if fam == "quote":
            return (f["parts"] + f["hours"] * f["rate"] * (100 - x) / 100) * F(118, 100)
        if fam == "instalments":
            return (f["total"] + x) / f["months"]
    except (TypeError, ZeroDivisionError):
        return None
    return base


# 5. longest-number blind trick: the answer is the base method on the three numbers
#    nearest the question mark (ignores leading distractors but not trailing ones)
def rule_tail_numbers(q):
    fam = family(q)
    n = nums(q)
    try:
        if fam == "capacity":
            w, h, j = n[-3], n[-2], n[-1]
            return w * _fl(h / j)
        if fam == "inventory":
            return max(F(0), n[-1] - n[-2])
        if fam == "instalments":
            return n[-2] / n[-1]
        if fam == "quote":
            return (n[-4] + n[-3] * n[-2]) * F(118, 100)
    except (IndexError, ZeroDivisionError):
        return None
    return None


# 6. constant guess per family: the most common gold value shape
def rule_constant(q):
    return {"inventory": F(24), "capacity": F(20), "quote": None, "instalments": F(680)}.get(family(q))


RULES = {
    "base_method": rule_base_method,
    "keywords": rule_keywords,
    "positions": rule_positions,
    "extra_number": rule_extra_number,
    "tail_numbers": rule_tail_numbers,
    "constant": rule_constant,
}


def score(path_en="/tmp/v3-spec4/items-en.jsonl", path_he="/tmp/v3-spec4/items-he.jsonl"):
    out = {}
    for lang, path in (("en", path_en), ("he", path_he)):
        items = [json.loads(l) for l in open(path, encoding="utf-8")]
        for name, fn in RULES.items():
            right = {}
            for d in items:
                try:
                    v = fn(d["q"])
                except Exception:
                    v = None
                right[d["id"]] = v is not None and F(v) == F(d["gold"]["value"])
            pairs = {}
            for d in items:
                pairs.setdefault(d["pair"], []).append(right[d["id"]])
            out[(lang, name)] = (sum(right.values()), len(items), sum(all(v) for v in pairs.values()), len(pairs),
                                 sorted(p for p, v in pairs.items() if all(v)))
    return out


if __name__ == "__main__":
    res = score()
    for (lang, name), (ri, ni, rp, np_, which) in res.items():
        print(f"{lang} {name:14} items {ri:2}/{ni}  pairs {rp:2}/{np_}  {', '.join(w.split(':', 1)[1] for w in which)}")
