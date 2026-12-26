"""Shallow heuristics that try to score the v3 contrast PAIRS without understanding.

Each rule_*(question) -> float | None takes only the question text (English or
Hebrew) and returns a number (the unit is not predicted). None = no guess.
They use keyword tricks, number positions and text-blind formulas only: no
parsing of meaning, no knowledge of gold, no item ids.

Pair scores measured by eval_shortcuts.py on the 48+48 pairs are listed in
the report, not here.
"""
import re
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True

_NUM = re.compile(r"\d+(?:\.\d+)?")

# sentences that only carry distractors (year, km, warranty months, job card, extension)
_DISTRACTOR_EN = re.compile(r"\bkm\b|served the area since|month warranty|job card number|phone extension")
_DISTRACTOR_HE = re.compile(r"ק״מ|משרתת את האזור מאז|אחריות של \d+ חודשים|כרטיס העבודה|השלוחה של")


def _out(x):
    if x is None:
        return None
    return float(x)


def _nums(q):
    return [F(x) for x in _NUM.findall(q)]


def _sentences(q):
    return re.split(r"(?<=[.?])\s+", q.strip())


def _clean_nums(q):
    """Numbers outside distractor sentences, without the 18 of '18% VAT'."""
    out = []
    for s in _sentences(q):
        if _DISTRACTOR_EN.search(s) or _DISTRACTOR_HE.search(s):
            continue
        s = re.sub(r"18% (VAT|מע״מ)", " ", s)
        out += _nums(s)
    return out


def _has(q, *words):
    return any(w in q for w in words)


def _family(q):
    if _has(q, "storeroom", "במחסן"):
        return "inventory"
    if _has(q, "invoiced", "חשבונית"):
        return "balance"
    if _has(q, "gross profit", "הרווח הגולמי"):
        return "profit"
    if _has(q, "technicians", "טכנאים"):
        return "capacity"
    if _has(q, "quoting", "הצעת מחיר"):
        return "quote"
    if _has(q, "monthly payments", "תשלומים חודשיים"):
        return "instalments"
    return None


VAT = F(118, 100)


def _floor(x):
    return F(x.numerator // x.denominator)


# ----------------------------------------------------------------- text-blind / position rules
def rule_largest_minus_smallest(question: str) -> float | None:
    """Text-blind: biggest number minus smallest number."""
    n = _nums(question)
    return _out(max(n) - min(n)) if len(n) >= 2 else None


def rule_last_minus_first(question: str) -> float | None:
    """Position: last number minus first number."""
    n = _nums(question)
    return _out(n[-1] - n[0]) if len(n) >= 2 else None


def rule_clean_second_minus_first_or_ratio(question: str) -> float | None:
    """Position on distractor-free numbers: |b-a| for two numbers, a/b if a is far larger."""
    n = _clean_nums(question)
    if len(n) < 2:
        return None
    a, b = n[0], n[1]
    if a > 4 * b and b <= 12:
        return _out(a / b)
    return _out(abs(b - a))


# ----------------------------------------------------------------- family keyword + base method
def _base(fam, n, clamp):
    if fam == "inventory":
        r = n[-1] - n[0]
    elif fam in ("balance", "profit"):
        r = n[0] - n[1]
    elif fam == "capacity":
        r = n[0] * _floor(n[1] / n[2])
    elif fam == "quote":
        r = (n[0] + n[1] * n[2]) * VAT
    elif fam == "instalments":
        r = n[0] / n[-1]
    else:
        return None
    if clamp and fam in ("inventory", "balance"):
        r = max(F(0), r)
    return r


def rule_family_base_method(question: str) -> float | None:
    """Family by one keyword, the family's usual one-step method on positional numbers."""
    fam = _family(question)
    n = _clean_nums(question)
    if fam is None or len(n) < 2 or (fam in ("capacity", "quote") and len(n) < 3):
        return None
    return _out(_base(fam, n, clamp=False))


def rule_family_base_method_clamped(question: str) -> float | None:
    """Same, but never answer a negative amount owed / to order (the order_needed tool's clamp)."""
    fam = _family(question)
    n = _clean_nums(question)
    if fam is None or len(n) < 2 or (fam in ("capacity", "quote") and len(n) < 3):
        return None
    return _out(_base(fam, n, clamp=True))


def rule_family_number_count(question: str) -> float | None:
    """Family keyword + how many non-distractor numbers there are + their sizes; no variant keywords."""
    fam = _family(question)
    n = _clean_nums(question)
    if fam is None or len(n) < 2:
        return None
    k = len(n)
    if fam == "inventory":
        if k == 2:
            return _out(max(F(0), n[1] - n[0]))
        a, b, c = n[0], n[1], n[2]
        if b <= 5:                      # small middle number: number of repairs -> per-repair need
            return _out(max(F(0), b * c - a))
        if c < b:                       # small trailing number: a delivery
            return _out(max(F(0), b - a - c))
        return _out(max(F(0), c - (a - b)))  # middle number below stock: reserved
    if fam == "balance":
        if k == 2:
            return _out(max(F(0), n[0] - n[1]))
        return _out(n[0] - n[1] - n[2])
    if fam == "profit":
        if k == 2:
            return _out(n[0] - n[1])
        a, b, c = n[0], n[1], n[2]
        if b <= 50:                     # a percentage in the middle: discount
            return _out(a * (1 - b / 100) - c)
        return _out(a - b - c)
    if fam == "capacity":
        if k == 3:
            return _out(n[0] * _floor(n[1] / n[2]))
        if n[2] >= 15:                  # minutes in third place: a break
            return _out(n[0] * _floor((n[1] - n[2] / 60) / n[3]))
        return _out(n[0] * _floor(n[1] / n[2]) - n[3])
    if fam == "quote":
        if k == 3:
            return _out((n[0] + n[1] * n[2]) * VAT)
        p, h, r, x = n[0], n[1], n[2], n[3]
        if x <= 30:                     # small fourth number: a labour discount
            return _out((p + h * r * (1 - x / 100)) * VAT)
        return _out((p + h * r + x) * VAT)
    if fam == "instalments":
        if k == 2:
            return _out(n[0] / n[1])
        a, b, c = n[0], n[1], n[2]
        if b <= 12 and c <= 12:         # two small counts: payments, payments made
            return _out(a - c * a / b)
        if b <= 12:                     # small middle count, money last: a fee added
            return _out((a + c) / b)
        return _out((a - b) / c)        # money in the middle: a deposit
    return None


# ----------------------------------------------------------------- template keywords (the strong one)
def _template(question, filter_distractors=True):
    q = question
    fam = _family(q)
    if fam is None:
        return None
    if filter_distractors:
        n = _clean_nums(q)
    else:
        n = [x for x in _nums(re.sub(r"18% (VAT|מע״מ)", " ", q))]
    try:
        if fam == "inventory":
            if _has(q, "set aside", "שמורות"):
                h, r, N = n[:3]
                return max(F(0), N - (h - r))
            if _has(q, "delivery", "משלוח"):
                h, N, d = n[:3]
                return max(F(0), N - h - d)
            if _has(q, "Each of", "כל אחד מ"):
                h, k, p = n[:3]
                return max(F(0), k * p - h)
            return max(F(0), n[-1] - n[0])
        if fam == "balance":
            if _has(q, "credit note", "זיכוי"):
                return n[0] - n[1] - n[2]
            if _has(q, "April", "באפריל"):
                return n[0] - n[1] - n[2]
            if _has(q, "plus 18% VAT", "ועוד 18% מע״מ"):
                return n[0] * VAT - n[1]
            return max(F(0), n[0] - n[1])
        if fam == "profit":
            if _has(q, "including 18% VAT", "כולל 18% מע״מ"):
                return n[0] / VAT - n[1]
            if _has(q, "technician's time", "זמן הטכנאי"):
                return n[0] - n[1] - n[2]
            if _has(q, "discount", "הנחת"):
                return n[0] * (1 - n[1] / 100) - n[2]
            if _has(q, "refunded", "החזירה"):
                return n[0] - n[1] - n[2]
            return n[0] - n[1]
        if fam == "capacity":
            W, H = n[0], n[1]
            if _has(q, "minute break", "כולל הפסקה"):   # the base now says "with no break" / "ללא הפסקה"
                b, J = n[2], n[3]
                return W * _floor((H - b / 60) / J)
            J = n[2]
            if _has(q, "two technicians", "שני טכנאים"):
                return (W // 2) * _floor(H / J)
            if _has(q, "off sick", "חולה"):
                return (W - 1) * _floor(H / J)
            if _has(q, "already booked", "כבר נקבעו"):
                return W * _floor(H / J) - n[3]
            return W * _floor(H / J)
        if fam == "quote":
            p, h, r = n[0], n[1], n[2]
            if _has(q, "discount", "בהנחה"):
                return (p + h * r * (1 - n[3] / 100)) * VAT
            if _has(q, "call-out", "דמי הגעה"):
                return (p + h * r + n[3]) * VAT
            if _has(q, "labour only", "לעבודה בלבד"):
                return p + h * r * VAT
            if _has(q, "deposit", "מקדמה"):
                return (p + h * r) * VAT - n[3]
            return (p + h * r) * VAT
        if fam == "instalments":
            if _has(q, "have been made", "כבר שולמו"):
                T, k, m = n[0], n[1], n[2]
                return T - m * T / k
            if _has(q, "deposit", "מקדמה"):
                return (n[0] - n[1]) / n[2]
            if _has(q, "plus 18% VAT", "ועוד 18% מע״מ"):
                return n[0] * VAT / n[1]
            if _has(q, "arrangement fee", "דמי הסדר"):
                return (n[0] + n[2]) / n[1]
            return n[0] / n[1]
    except (IndexError, ZeroDivisionError):
        return None
    return None


def rule_template_keywords(question: str) -> float | None:
    """One keyword per variant template (English + Hebrew) and fixed number positions."""
    return _out(_template(question, True))


def rule_template_keywords_no_distractor_filter(question: str) -> float | None:
    """The same template rule without dropping distractor sentences (shows what the distractors cost)."""
    return _out(_template(question, False))


RULES = {name: fn for name, fn in globals().items() if name.startswith("rule_") and callable(fn)}
