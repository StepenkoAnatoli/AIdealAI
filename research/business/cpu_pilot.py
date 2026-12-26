"""Offline research baseline. Python 3.10+, standard library, no external actions."""
import math
import re
import unicodedata
from collections import Counter
from decimal import Decimal
from time import perf_counter

# Original synthetic examples. Never use customer conversations by default.
TRAIN = {
    "status": ["where is my order", "track my package", "order delivery status",
               "איפה ההזמנה שלי", "מעקב משלוח", "מתי החבילה תגיע"],
    "invoice": ["send a copy of the invoice", "I need my receipt", "invoice for my order",
                "אפשר העתק חשבונית", "שלח לי קבלה", "חשבונית מס בבקשה"],
    "booking": ["book an appointment", "move my appointment", "schedule a service visit",
                "לקבוע תור למוסך", "אפשר להזיז את התור", "קביעת פגישה"],
    "quote": ["request a price quote", "how much does it cost", "estimate for repairs",
              "הצעת מחיר לתיקון", "כמה עולה הטיפול", "מחיר עבור עבודה"],
    "handoff": ["I demand a refund", "cancel my order", "speak to a manager",
                "אני רוצה החזר כספי", "ביטול הזמנה", "לדבר עם מנהל"],
}
TEST = {
    "status": ["can you track my order", "when will my package arrive",
               "מה מצב המשלוח", "איפה החבילה שלי"],
    "invoice": ["email my invoice please", "get me a receipt",
                "אני צריך חשבונית", "איפה הקבלה שלי"],
    "booking": ["book me a service visit", "change the appointment please",
                "רוצה לקבוע תור", "צריך להזיז פגישה"],
    "quote": ["price quote please", "how much for repairs",
              "אשמח להצעת מחיר", "כמה עולה תיקון"],
    "handoff": ["I want a refund", "get me your manager",
                "אפשר לקבל החזר", "איפה המנהל"],
    "review": ["hello", "the brakes failed", "שלום", "יש ריח של גז",
               "refund and book an appointment", "ביטול וגם חשבונית"],
}

# Any of these stops an automatic route: danger, "not", cancelling and complaints. The list is short
# and will miss other wordings, so it lowers the risk and does not remove it.
CAUTION = re.compile(
    r"\b(?:brakes?|braking|steering|airbag|smoke|smoking|gas|fuel|fire|burn(?:ing|t)?|leak(?:s|ing)?|sparks?"
    r"|not|no|never|cannot|dont|stop|\w+n't|cancel\w*|wrong|mistake|scam|complain\w*|lawyer)\b"
    r"|(?<![א-ת])[והבלשמכ]{0,2}(?:בלמים|ברקסים|הגה|עשן|גז|דלק|אש|שריפה|נשרף|נזילה|דולף"
    r"|לא|אל|בלי|לבטל|תבטל|תבטלו|ביטול|טעות|שגוי|רמאות|תלונה)(?![א-ת])")


def features(message):
    words = re.findall(r"[a-zא-ת]+", unicodedata.normalize("NFKC", message).casefold())
    return Counter(w[i:i+n] for word in words for w in [" " + word + " "]
                   for n in (3, 4) for i in range(len(w) - n + 1))


def norm(x):
    return math.sqrt(sum(v*v for v in x.values())) or 1


def fit():
    return {label: [features(t) for t in texts] for label, texts in TRAIN.items()}


def route(index, message):
    x = features(message)
    length = norm(x)
    scores = []
    for label, examples in index.items():
        score = max(sum(v * other[k] for k, v in x.items()) / (length * norm(other))
                    for other in examples)
        scores.append((score, label))
    scores.sort(reverse=True)
    best, label = scores[0]
    if best < 0.30 or best - scores[1][0] < 0.10 or scores[1][0] >= 0.30:
        return "review"
    text = unicodedata.normalize("NFKC", message).casefold().replace("’", "'")
    return "review" if label != "handoff" and CAUTION.search(text) else label


def quote_total(lines):
    """Integer quantities and integer agorot. No tax inference, fees or discounts."""
    if not lines or any(type(q) is not int or type(p) is not int or q <= 0 or p < 0
                        for q, p in lines):
        raise ValueError("check quantity and price")
    return Decimal(sum(q*p for q, p in lines)) / 100


def run():
    start = perf_counter()
    index = fit()
    fit_ms = (perf_counter() - start) * 1000
    assert not {x for v in TRAIN.values() for x in v} & {x for v in TEST.values() for x in v}
    assert quote_total([(2, 12550), (1, 9900)]) == Decimal("350.00")
    for invalid in ([], [(0, 100)], [(1, -1)], [(True, 10)], [(1, 1.4)]):
        try:
            quote_total(invalid)
        except ValueError:
            continue
        raise AssertionError(invalid)
    for language, regex in [("HE", "[א-ת]"), ("EN", "[a-z]")]:
        pairs = [(label, text) for label, cases in TEST.items() for text in cases
                 if re.search(regex, text)]
        outcomes = [(label, route(index, text), text) for label, text in pairs]
        print(language, sum(a == b for a, b, _ in outcomes), "/", len(pairs))
        for a, b, text in outcomes:
            if a != b:
                print(f"  {text!r} expected {a}, got {b}")
    start = perf_counter()
    for _ in range(100):
        for cases in TEST.values():
            for text in cases:
                route(index, text)
    print(f"Index {fit_ms:.2f} ms, routing {(perf_counter()-start)*1000/2600:.3f} ms/query")


if __name__ == "__main__":
    run()
