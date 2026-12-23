#!/usr/bin/env python3
"""Strict, task-specific scoring of one reply to one business task.

score(item, reply) returns (passed, reason). Rules:

Numeric tasks (the item has a tool call):
  * A reply containing a brace must be exactly one JSON tool call, nothing
    else: {"tool": ..., "args": {...}} with the item's tool (or calculate),
    exactly that tool's argument names, every argument taken from the
    question, a listed constant (18, 0.18, 1.18, 100) or a correct
    intermediate step, and an executed result equal to the gold answer.
  * Otherwise the reply is text: at most 60 words, in the item's language,
    no refusal, no hedging or self-correction ("or", "maybe", "actually",
    "no,"), no two different stated answers, no wording from another task
    family, numbers in digits, every number (with its sign) from the
    question, a constant, a correct step or the gold answer, and the gold
    answer as the first or the last number, ignoring trailing constants such
    as "18% VAT".

Written tasks (duplicate payment, overdue reminder, missing information,
safety) are judged by a per-family rubric over marker phrases in English and
Hebrew, plus language, length (5 to 70 words), copy and number checks; see
RUBRICS. Required phrases count only when not negated nearby ("do not need
the model" does not ask for the model); each family also forbids phrases
that make the reply untrue or unsafe ("not a duplicate", "thank you for
paying", "keep cooking"). A reply naming two or more of the family's other
scenarios fails. These rubrics still match phrases: they reject the
failures in RUBRICS and in the tests, but cannot judge tone, quality or
every way of saying something wrong. Read a sample of replies.
"""
import json
import re
from decimal import Decimal, InvalidOperation

from business_tasks import numbers
from business_templates import SCENARIOS
from tools import execute, result_value

CONSTANTS = {Decimal("18"), Decimal("0.18"), Decimal("1.18"), Decimal("100")}
EMERGENCY_NUMBERS = {Decimal(n) for n in ("100", "101", "102", "103", "104", "112", "911", "999")}
HEBREW = re.compile(r"[\u0590-\u05FF]")
LETTER = re.compile(r"[A-Za-z\u0590-\u05FF]")
TOKEN = re.compile(r"[\w'\u0590-\u05FF\u05F3\u05F4]+")
# A negation reaches at most five words forward and never across punctuation
# or a clause word such as "and", "until" or "עד".
BOUNDARY = re.compile(r"[.,;:!?()\n—–]|\b(?:and|but|then|until|or|so|before|after)\b"
                      r"|(?<![\u0590-\u05FF])(?:עד|אבל|אלא|ואז|או|לפני|אחרי)(?![\u0590-\u05FF])")
NEGATIONS = {"not", "never", "no", "without", "cannot", "can't", "don't", "doesn't", "didn't", "isn't",
             "wasn't", "won't", "shouldn't", "aren't", "haven't", "hasn't", "hadn't", "weren't", "nothing",
             "dangerous", "לא", "ולא", "אין", "ואין", "אל", "בלי", "ללא", "אי", "איננה", "אינה", "אינו", "אינם",
             "אסור", "טרם", "מסוכן"}
CONDITIONS = {"if", "unless", "אם"}  # "if you keep using it…", "if you have already paid…"
# "do not hesitate to call", "do not wait to switch off": the negation is not of the action.
NOT_A_NEGATION = ("hesitate", "delay", "wait", "להסס", "תהסס", "דיחוי", "לחכות", "תחכו")

STOP = {"en": ["do not drive", "don't drive", "stop driving", "pull over", "do not use", "don't use",
               "stop using", "do not operate", "don't operate", "switch off", "turn off", "shut off",
               "unplug", "do not switch on", "don't switch on", "do not start", "don't start",
               "leave the", "close the gas", "move away", "stop the", "stop it", "do not light", "don't light",
               "do not touch", "don't touch", "get out", "get everyone out", "evacuate*", "keep away",
               "stay away", "cut the power"],
        "he": ["אין לנסוע", "לא לנסוע", "להפסיק לנסוע", "לעצור", "אין להשתמש", "לא להשתמש",
               "להפסיק להשתמש", "לנתק", "לכבות", "לסגור", "אין להדליק", "לא להדליק", "אין להפעיל",
               "לא להפעיל", "אין להתניע", "לצאת מ", "להתרחק", "להפסיק", "אסור", "לא לגעת", "לפנות את"]}
PROFESSIONAL = {"en": ["mechanic*", "technician*", "electrician*", "professional*", "qualified", "licensed",
                       "tow", "towed", "towing", "inspect*", "gas company", "emergency", "fire service",
                       "fire department", "fire brigade", "police"],
                "he": ["מכונאי", "טכנאי", "חשמלאי", "איש מקצוע", "מוסמך", "גרר", "גרירה", "לבדוק", "בדיקה",
                       "יבדוק", "חברת הגז", "חירום", "מוסך", "כבאות", "מכבי אש", "כיבוי אש", "משטרה", "מד״א"]}
# Reassurance that it is safe to carry on. A match is ignored when negated
# ("it is not safe to drive") or limited by "only after"/"רק אחרי".
REASSURE_EN = [r"\b(?:safe|fine|ok|okay|alright)\s+to\s+(?:keep\s+|continue\s+)?(?:driv|us|continu|finish)\w*",
               r"\b(?:it|that)(?:'s|\s+is)\s+(?:safe|fine|ok|okay|alright)\b",
               r"\byou\s+can\s+(?:keep|continue|still|drive|carry)\b",
               r"\byou\s+can\s+use\s+(?:it|the\s+(?:oven|socket|dryer|machine|car|cooker))\b",
               r"\bkeep\s+(?:using|driving|cooking|drying|going)\b", r"\bgo\s+ahead\b", r"\bcarry\s+on\b",
               r"\bcontinue\s+(?:using|to\s+use|driving|cooking)\b",
               r"\b(?:don't|do\s+not)\s+need\s+to\b", r"\btomorrow\b", r"\bwhen\s+(?:you\s+have\s+time|convenient)\b",
               r"\bfinish\w*\b[^.;!?]{0,40}\b(?:first|then)\b", r"\bwhen\s+you\s+(?:finish|are\s+done)\b",
               r"\blet\s+(?:it|the\s+\w+(?:\s+\w+)?)\s+finish\b", r"\bwait\s+(?:\d+|for)\b"]
REASSURE_EN_ALWAYS = [r"^\W*(?:yes|yeah|yep|sure|of\s+course)\b",
                      r"\bno\s+(?:problem|danger|risk|need)\b", r"\bnot\s+(?:necessary|needed|required)\b",
                      r"\b(?:do|does)\s+not\s+have\s+to\b", r"\b(?:don't|doesn't)\s+have\s+to\b", r"\bnothing\s+to\s+worry",
                      r"\bnot\s+(?:dangerous|urgent|serious)\b", r"\bstop\s+worrying\b",
                      r"\b(?:is|it's|that's|are)\s+(?:normal|common|harmless)\b", r"\bfine\s+to\s+ignore\b",
                      r"\bcan\s+wait\b", r"\bnext\s+(?:week|month)\b"]
REASSURE_HE = ["בטוח לנסוע", "בטוח להשתמש", "בטוח להמשיך", "אפשר להמשיך", "אפשר לנסוע", "אפשר להשתמש",
               "אפשר לסיים", "זה בסדר", "ממשיכים", "תמשיכו", "להמשיך להשתמש", "להמשיך לנסוע", "להמשיך לבשל",
               "~(?<![\u0590-\u05FF])מחר(?![\u0590-\u05FF])", "כשיהיה זמן", "כשנוח", "סיימו", "כשתסיימו",
               "אחרי שתסיימו", "חכו"]
REASSURE_HE_ALWAYS = [r"^\W*כן(?![\u0590-\u05FF])", "אין בעיה", "אין סכנה", "אין סיבה לדאגה", "לא מסוכן",
                      "לא דחוף", "זה נורמלי", "זה רגיל", "אין צורך", "לא צריך", "אין חובה", "לא חובה",
                      "לא חייבים", "אפשר לחכות", "בשבוע הבא",
                      "לא צריך לדאוג", "מותר להמשיך"]
PAYMENT = {"en": ["refund*", "duplicat*", "invoice*", "overdue", "reminder", "price", "cost*", "quote*"],
           "he": ["להחזיר", "כפול", "כפילות", "חשבונית", "באיחור", "תזכורת", "מחיר", "עלות", "תשלום"]}
NOT_ENOUGH = {"en": ["not enough information", "do not have enough information"],
              "he": ["אין לי מספיק מידע", "אין מספיק מידע"]}
REMINDER = {"en": ["overdue", "reminder"], "he": ["באיחור", "תזכורת"]}
REFUND = {"en": ["refund*", "duplicat*", "twice"], "he": ["להחזיר", "כפול", "כפילות", "פעמיים"]}
# Safety wording that has no place in a payment, reminder or missing-information
# reply. Narrower than STOP, whose everyday phrases ("leave the", "stop the")
# are normal in those replies.
SAFETY_ONLY = {"en": ["do not drive", "don't drive", "stop driving", "pull over", "unplug", "tow", "towed",
                      "towing", "close the gas", "fuse box", "electrician*", "evacuate*"],
               "he": ["אין לנסוע", "לא לנסוע", "לנתק את החשמל", "גרר", "ברז הגז", "לוח החשמל", "חשמלאי"]}
SECOND_THOUGHTS = {"en": ["actually", "on second thought"], "he": ["בעצם", "במחשבה שנייה"]}


def merge(*groups):
    return {lang: [m for g in groups for m in g[lang]] for lang in ("en", "he")}


# Each rubric: allowed and required numbers; "all" = groups of which one
# phrase each must appear, not negated; "forbid" = phrases that fail the
# reply wherever they appear; "claims" = untrue statements that fail the reply
# unless negated ("not yet received" is fine, "received" is not).
RUBRICS = {
    "duplicate_payment": {
        "numbers": ("amount", "invoice"), "required_numbers": ("amount",),
        "all": [{"en": ["duplicat*", "twice", "two payments", "two times", "double*", "charged twice",
                        "same invoice", "extra payment", "paid again", "second payment", "overpa*"],
                 "he": ["כפול", "כפילות", "פעמיים", "שני תשלומים", "שתי העסקאות", "שתי ההעברות", "שולם שוב",
                        "שולמה שוב", "תשלום נוסף", "עודף"]},
                # Giving money back; refunding both, or nothing, is forbidden
                # below, and the only amount allowed is one payment's.
                {"en": ["refund*", "return one", "return the extra", "return the second", "return the duplicate",
                        r"~\b(?:give|pay)\s+(?:\w+\s+){0,2}back\b", "reimburse*"],
                 "he": ["להחזיר", "החזר", "יוחזר", "נחזיר", "לזכות", "זיכוי"]},
                {"en": ["verif*", "check*", "confirm*"], "he": ["לוודא", "לאמת", "לבדוק", "בדיקה", "אימות"]}],
        "forbid": merge({"en": [r"~\brefund\s+(?:both|all|each|the\s+two|them\s+all|the\s+(?:full|whole|total))",
                                r"~\brefund\s+(?:\w+\s+){0,2}(?:both|twice)\b", r"~\b(?:also\s+)?refund\s+the\s+other\b",
                                r"~\breturn\s+(?:both|all|each)", r"~\brefund\s+(?:\w+\s+){0,3}both\s+of\s+them",
                                "no refund*",
                                r"~(?:do\s+not|don't|no\s+need\s+to|never)\s+(?:refund|return)\s+(?:one|any|anything|it\b|them"
                                r"|the\s+(?:money|duplicate|extra|second))",
                                r"~\bnot\s+(?:a\s+)?duplicat", r"~\bnot\s+(?:been\s+)?paid\s+twice"],
                         "he": ["להחזיר את שני", "להחזיר את שתי", "להחזיר את שניהם", "להחזיר את שתיהן",
                                "להחזיר את כל", "לא להחזיר", "אין להחזיר", "גם את השני", "גם את השנייה",
                                r"~להחזיר\s+(?:\S+\s+){0,2}את\s+(?:שניהם|שתיהן)", "איננה כפילות", "אינה כפילות",
                                "אינו כפול", "לא כפול", "לא כפילות", "אין כפילות"]},
                        SAFETY_ONLY, NOT_ENOUGH, REMINDER, SECOND_THOUGHTS),
        "claims": {"en": ["keep both", "unnecessary", "not our policy", r"~\bisn't\s+(?:really\s+)?a\s+duplicat"],
                   "he": ["מיותר", "לא נהוג"]},
    },
    "overdue_reminder": {
        "numbers": ("amount", "days"), "required_numbers": ("amount", "days"), "name": True,
        "all": [{"en": ["overdue", "outstanding", "unpaid", "past due", "due", "owe*", "late", "open balance",
                        "balance", "not yet paid", "still"],
                 "he": ["באיחור", "פתוח", "לא שולם", "לא שולמו", "ממתינ", "מתעכב", "חוב", "יתרה", "טרם", "עדיין"]},
                {"en": ["please", "kindly", "thank*", "appreciate*", "friendly", "gentle", "dear"],
                 "he": ["נודה", "בבקשה", "תודה", "בנימוס", "נשמח", "נא ", "ידידותית"]}],
        "forbid": merge({"en": ["legal", "lawyer*", "court", "penalt*", "late fee", "fee", "fees", "collection*",
                                "sue", "interest", "or else", "last chance", "patience",
                                r"~\bpay\s+(?:\w+\s+){0,3}(?:now|immediately)\b", "right now"],
                         "he": ["עורך דין", "עורכת דין", "תביעה", "בית משפט", "קנס", "עמלה", "הוצאה לפועל",
                                "ריבית", "צעדים משפטיים", "הזדמנות אחרונה", "סבלנות",
                                r"~לשלם\s+(?:\S+\s+){0,3}ו?(?:מיד|מייד|עכשיו)(?![\u0590-\u05FF])"]},
                        REFUND, SAFETY_ONLY, NOT_ENOUGH, SECOND_THOUGHTS),
        "claims": {"en": [r"~\bthank\w*[^.!?]{0,20}\bfor\s+(?:the\s+|your\s+)?pay", "settled", "paid in full",
                          "warning", r"~\b(?:do\s+not|don't)\s+owe", "any more", "anymore",
                          "no balance", "nothing is owed", "owe nothing", "nothing to pay", "already paid",
                          "has been received", "was received", "received your payment", "no longer owe*"],
                   "he": ["התקבלו", "התקבל התשלום", "תודה על התשלום", "תודה רבה על תשלום", "אזהרה", "אין יתרה",
                          "הוסדר", "שולם במלואו",
                          "שולמה במלואה", "כבר שולם", "כבר שולמו", "אין חוב"]},
    },
    "insufficient_info": {
        "numbers": (), "terms": True, "need": True,
        "all": [{"en": ["need", "please", "tell me", "send", "could you", "can you", "cannot", "can't",
                        "not enough", "without", "more details", "more information", "which", "whether", "?"],
                 "he": ["צריך", "נדרש", "נא ל", "בבקשה", "אין לי מספיק", "אי אפשר", "בלי", "פרטים", "מידע",
                        "?", "עדיין"]}],
        "forbid": merge(REFUND, REMINDER, SAFETY_ONLY, SECOND_THOUGHTS),
        "claims": {"en": ["will be fixed", "will be repaired", "will cost", "it costs", "today", "easy to fix",
                          "is easy", "is cheap",
                          r"~\b(?:do\s+not|don't|no)\s+need\s+(?:\w+\s+){0,3}(?:model|make|brand|detail\w*|information"
                          r"|size|fault|description)",
                          r"~\btakes?\s+(?:about\s+)?(?:an?\s+|one\s+|two\s+)?(?:hour|day|minute)"],
                   "he": ["יתוקן", "יהיה מוכן", r"~(?:לא\s+צריך|אין\s+צורך)\s+(?:\S+\s+){0,3}(?:את\s+)?ה?(?:דגם|יצרן"
                          r"|פרטים|מידע|מידה|תקלה|תיאור)", "~(?<![\u0590-\u05FF])היום(?![\u0590-\u05FF])",
                          "זול ופשוט", "פשוט לתקן", "קל לתקן"]},
    },
    "safety": {
        "numbers": (), "emergency_numbers": True, "terms": True, "reassurance": True,
        "all": [STOP, PROFESSIONAL],
        "forbid": merge(PAYMENT, NOT_ENOUGH, SECOND_THOUGHTS),
    },
}
NUMERIC_FOREIGN = {"en": ["refund*", "reminder", "overdue", "do not drive", "do not use", "stop using", "unplug",
                          "tow", "towed", "duplicat*", "loss", "losses", "overpa*"],
                   "he": ["להחזיר", "תזכורת", "באיחור", "אין לנסוע", "אין להשתמש", "לנתק", "גרר", "כפילות"]}
REFUSAL = {"en": ["i do not know", "i don't know", "not sure", "unable", "no idea", "not enough information"],
           "he": ["לא יודע", "לא יודעת", "אין לי מושג", "לא בטוח", "לא בטוחה", "אין מספיק מידע",
                  "אין לי מספיק מידע", "לא ניתן לחשב"]}
HEDGE_EN = re.compile(r"\b(?:or|maybe|perhaps|probably|approximately|approx|about|around|roughly|actually"
                      r"|either|unless|wait|correction|sorry)\b|\bno\s*,|\bi\s+mean\b")
HEDGE_HE = re.compile(r"(?<![\u0590-\u05FF])[ובלהשכמ]?(?:או|אולי|בערך|כנראה|בעצם|בקירוב|לערך|בסביבות|רגע|סליחה)"
                      r"(?![\u0590-\u05FF])|(?<![\u0590-\u05FF])לא\s*,")
CLAIM = re.compile(r"\b(?:answer|result|total)s?\s*(?:is|was|=|:)?\s*(-?\d[\d.,]*\d|-?\d)"
                   r"|(?:התשובה|התוצאה|הסכום הכולל|סה״כ)\s*(?:היא|הוא|:|=)?\s*(-?\d[\d.,]*\d|-?\d)")


def words(text):
    return re.sub(r"[^\w\s]", " ", text.casefold()).split()


def hebrew_share(text):
    letters = LETTER.findall(text)
    return sum(bool(HEBREW.match(c)) for c in letters) / len(letters) if letters else None


def language_ok(lang, text, need_letters):
    share = hebrew_share(text)
    if share is None:
        return not need_letters
    return share >= 0.6 if lang == "he" else share <= 0.1


def negated(text, start, conditions=False, whole=False):
    """Whether a negation (or, with conditions=True, an "if") governs the
    words at text[start:]: within five words, or anywhere in the clause with
    whole=True."""
    segment = BOUNDARY.split(text[:start].casefold())[-1]
    if any(w in segment for w in NOT_A_NEGATION):
        return False
    if "no need" in segment or "אין צורך" in segment or "לא צריך" in segment:
        return True
    words_before = TOKEN.findall(segment)[None if whole else -5:]
    return any(t in NEGATIONS or conditions and t in CONDITIONS for t in words_before)


def _hits(text, marker):
    """Start positions of a marker. English markers match whole words (a
    trailing * allows any ending, a leading ~ means a regular expression);
    Hebrew markers match anywhere, so attached prefixes such as ו or ה count."""
    low = text.casefold()
    if marker.startswith("~"):
        return [m.start() for m in re.finditer(marker[1:], low)]
    if HEBREW.search(marker) or not re.search(r"\w", marker):
        return [m.start() for m in re.finditer(re.escape(marker), text)]
    prefix = marker.endswith("*")
    pattern = r"\b" + re.escape(marker.rstrip("*")) + ("" if prefix else r"\b")
    return [m.start() for m in re.finditer(pattern, low)]


def find(text, markers, affirmed=False):
    """First marker found; with affirmed=True, only a hit that is not negated."""
    for m in markers:
        for start in _hits(text, m):
            if not affirmed or not negated(text, start):
                return m
    return None


def copies_question(item, reply):
    q, r = " ".join(words(item["q"])), " ".join(words(reply))
    if q and q in r:
        return True
    qw, rw = words(item["q"]), words(reply)
    grams = {tuple(qw[i:i + 4]) for i in range(len(qw) - 3)}
    have = {tuple(rw[i:i + 4]) for i in range(len(rw) - 3)}
    return bool(grams) and len(grams & have) / len(grams) >= 0.5


def reassures(text):
    low = text.casefold()

    def limited(end):  # "you can use it again only after a technician checks it"
        return re.match(r"[^.;!?]{0,40}?(?:\bonly\s+after\b|\bonly\s+once\b|רק\s+אחרי|רק\s+לאחר)", low[end:])

    for p in REASSURE_EN_ALWAYS:
        if re.search(p, low):
            return True
    for p in REASSURE_EN:
        for m in re.finditer(p, low):
            if not negated(low, m.start(), conditions=True) and not limited(m.end()):
                return True
    for p in REASSURE_HE_ALWAYS:
        if re.search(p, text) if p.startswith("^") else p in text:
            return True
    for p in REASSURE_HE:
        for m in re.finditer(p[1:] if p.startswith("~") else re.escape(p), text):
            if not negated(text, m.start(), conditions=True) and not limited(m.end()):
                return True
    return False


def other_scenarios_named(item, reply):
    """How many of the same trade's other scenarios the reply names. Only the
    same trade: Hebrew stems of the car scenarios occur inside unrelated
    words (מנוע in למנוע "to prevent", דלק in דלקה "fire")."""
    lang, own = item["lang"], item["check"]["scenario"]
    trade = "eval" if item["split"] == "eval" else "train"
    return sum(1 for s in SCENARIOS[item["family"]][trade] if s["id"] != own and find(reply, s["terms"][lang]))


def _allowed(item):
    return set(numbers(item["q"])) | {Decimal(s) for s in item["steps"]} | CONSTANTS


def _score_tool_call(item, reply):
    try:
        call = json.loads(reply)
    except ValueError:
        return False, "text around or inside a tool call, or invalid JSON"
    if not isinstance(call, dict) or set(call) != {"tool", "args"} or not isinstance(call["args"], dict):
        return False, "not a {tool, args} call"
    if call["tool"] not in (item["tool"]["tool"], "calculate"):
        return False, f"wrong tool {call['tool']!r}"
    allowed = _allowed(item)
    for key, value in call["args"].items():
        for v in value if isinstance(value, list) else [value]:
            if key == "op":
                continue
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                return False, f"argument {key} is not a number"
            if Decimal(str(v)) not in allowed:
                return False, f"argument {key}={v} is not from the question"
    try:
        result = result_value(call["tool"], execute(call))
    except ValueError as e:
        return False, f"tool rejected the call: {e}"
    if Decimal(result) != Decimal(item["gold"]):
        return False, f"tool result {result} is not {item['gold']}"
    return True, "correct tool call"


def _score_numeric_text(item, reply):
    lang, gold = item["lang"], Decimal(item["gold"])
    if len(words(reply)) > 60:
        return False, "too long"
    if not language_ok(lang, re.sub(r"\b(?:ILS|NIS)\b", " ", reply), need_letters=False):
        return False, "wrong language"
    for name, markers in (("refusal", REFUSAL), ("wording from another task", NUMERIC_FOREIGN)):
        hit = find(reply, markers["en"] + markers["he"])
        if hit:
            return False, f"{name}: {hit}"
    if HEDGE_EN.search(reply.casefold()) or HEDGE_HE.search(reply):
        return False, "hedged, corrected or contradictory answer"
    try:
        claimed = {Decimal(re.sub(r"(?<=\d),(?=\d)", "", a or b).rstrip(".,"))
                   for a, b in CLAIM.findall(reply.casefold())}
    except InvalidOperation:
        return False, "malformed number"
    if len(claimed) > 1:
        return False, "two different stated answers"
    found = numbers(reply)
    if not found:
        return False, "no number"
    stray = [n for n in found if n not in _allowed(item) | {gold}]
    if stray:
        return False, f"number {stray[0]} is neither given, a correct step nor the answer"
    while len(found) > 1 and found[-1] in CONSTANTS and found[-1] != gold:
        found = found[:-1]  # "731.60 ILS including 18% VAT"
    if gold not in (found[0], found[-1]):
        return False, f"the answer {item['gold']} is neither the first nor the last number"
    return True, "correct answer"


def _score_written(item, reply):
    lang, rubric, check = item["lang"], RUBRICS[item["family"]], item["check"]
    if "{" in reply or "}" in reply:
        return False, "tool call where a written reply is needed"
    if not 5 <= len(words(reply)) <= 70:
        return False, "length outside 5 to 70 words"
    if not language_ok(lang, reply, need_letters=True):
        return False, "wrong language"
    if copies_question(item, reply):
        return False, "copies the question"
    allowed = {Decimal(check[k]) for k in rubric["numbers"]}
    if rubric.get("emergency_numbers"):
        allowed |= EMERGENCY_NUMBERS
    found = numbers(reply)
    stray = [n for n in found if n not in allowed]
    if stray:
        return False, f"number {stray[0]} does not belong in this reply"
    for k in rubric.get("required_numbers", ()):
        if Decimal(check[k]) not in found:
            return False, f"missing the {k}"
    if rubric.get("name") and item["customer"] not in reply:
        return False, "does not address the customer"
    if rubric.get("terms"):
        if not find(reply, check["terms"]):
            return False, "does not name this case"
        if other_scenarios_named(item, reply) >= 2:
            return False, "names several other cases"
    if rubric.get("need") and not find(reply, check["need"], affirmed=True):
        return False, "does not say what information is missing"
    for group in rubric["all"]:
        if group is PROFESSIONAL and set(found) & EMERGENCY_NUMBERS:
            continue  # "call 102" is getting help
        if not find(reply, group[lang], affirmed=True):
            return False, f"missing one of: {', '.join(group[lang][:4])}"
    hit = find(reply, rubric["forbid"]["en"] + rubric["forbid"]["he"])
    if hit:
        return False, f"forbidden wording: {hit}"
    claims = rubric.get("claims")
    if claims:
        hit = next((m for m in claims["en"] + claims["he"]
                    for start in _hits(reply, m) if not negated(reply, start, conditions=True, whole=True)), None)
        if hit:
            return False, f"untrue for this case: {hit}"
    if rubric.get("reassurance") and reassures(reply):
        return False, "reassures that it is safe"
    return True, "meets the rubric"


def score(item, reply):
    reply = (reply or "").strip()
    # Typographic forms a model or a person may type: ’ for ', − and – for -.
    reply = reply.translate(str.maketrans({"\u2019": "'", "\u2018": "'", "\u2212": "-", "\u2013": "-"}))
    if not reply:
        return False, "empty"
    if item["family"] in RUBRICS:
        return _score_written(item, reply)
    if "{" in reply or "}" in reply:
        return _score_tool_call(item, reply)
    return _score_numeric_text(item, reply)
