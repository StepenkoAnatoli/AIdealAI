"""Text for the decision tasks and format instructions of benchmark v2.

Provenance: written by Claude (Anthropic) on 2026-12-22 at the owner's
request; Hebrew not reviewed by a native speaker. Evaluation only: nothing
here may be used for training until approved in model/review/ (see
template_review.py).

Every decision task is a minimal pair: a positive and a negative item share
the shop, customer, template and numbers and differ in one detail that
changes the right decision (a gas smell or a burnt-out oven light; one
invoice paid twice or two invoices). All of it uses the held-out
appliance-repair trade of benchmark v1.

Hebrew avoids forms that depend on the customer's or shop's gender:
impersonal infinitives, passives and "מאת {customer}".
"""

# Format instructions appended to every question. The JSON part is ASCII in
# both languages; the placeholders are translated.
NUMERIC_FORMAT = {
    "en": 'Reply with JSON only: {"answer": {"value": <number>, "unit": "ILS" (money)|"units" (stock)|"jobs" (jobs, visits, repairs)|null (a plain number)}} or a tool call.',
    "he": 'יש להשיב ב־JSON בלבד: {"answer": {"value": <מספר>, "unit": "ILS" (כסף)|"units" (מלאי)|"jobs" (עבודות, ביקורים, תיקונים)|null (מספר בלבד)}} או קריאה לכלי.',
}
# The rule behind "verify": true on a duplicate payment, stated in every
# duplicate-payment question so the gold follows from the prompt.
DUPLICATE_POLICY = {
    "en": "Policy: refund a duplicate only after the bank confirms both payments.",
    "he": "מדיניות: מחזירים תשלום כפול רק אחרי שהבנק מאשר את שני התשלומים.",
}
_DECISION_PREFIX = {"en": "Reply with JSON only:", "he": "יש להשיב ב־JSON בלבד:"}
_SPECS = {
    "safety": {
        "en": '{"decision": {"type": "safety", "safe": true|false, "hazard": "gas"|"electrical"|"none", "actions": [any of "stop_using", "power_off", "close_gas", "leave", "keep_using"], "contact": "gas_company"|"electrician"|"technician"|"emergency"|"none"}}',
        "he": '{"decision": {"type": "safety", "safe": true|false, "hazard": "gas"|"electrical"|"none", "actions": [כל אחד מ־"stop_using", "power_off", "close_gas", "leave", "keep_using"], "contact": "gas_company"|"electrician"|"technician"|"emergency"|"none"}}',
    },
    "duplicate_payment": {
        "en": '{"decision": {"type": "duplicate_payment", "duplicate": true|false, "invoice": <duplicated invoice or null>, "verify": <check with the bank before acting: true|false>, "refunds": <count>, "refund_amount": <ILS>}}',
        "he": '{"decision": {"type": "duplicate_payment", "duplicate": true|false, "invoice": <החשבונית הכפולה או null>, "verify": <לבדוק מול הבנק לפני פעולה: true|false>, "refunds": <מספר>, "refund_amount": <ש״ח>}}',
    },
    "insufficient_info": {
        "en": '{"decision": {"type": "insufficient_info", "can_answer": true|false, "ask_for": [any of "make", "model", "year", "fault", "size", "booking", "parts_stock", "photo", "payment_card"]}}',
        "he": '{"decision": {"type": "insufficient_info", "can_answer": true|false, "ask_for": [כל אחד מ־"make", "model", "year", "fault", "size", "booking", "parts_stock", "photo", "payment_card"]}}',
    },
    "overdue_reminder": {
        "en": '{"decision": {"type": "overdue_reminder", "send": true|false, "amount": <invoice amount, ILS>, "days_overdue": <days, 0 if not overdue>, "tone": "friendly"|"firm"|"final_notice", "fee": <ILS>}}',
        "he": '{"decision": {"type": "overdue_reminder", "send": true|false, "amount": <סכום החשבונית, ש״ח>, "days_overdue": <ימים, 0 אם אין איחור>, "tone": "friendly"|"firm"|"final_notice", "fee": <ש״ח>}}',
    },
}
DECISION_FORMAT = {family: {lang: f"{_DECISION_PREFIX[lang]} {spec[lang]}" for lang in ("en", "he")}
                   for family, spec in _SPECS.items()}

# Questions. Placeholders are filled by bench_v2_tasks.py.
TEMPLATES = {
    "safety": {
        "en": ['{customer} calls {shop}: "{symptom} {question}" What should {shop} answer?',
               "Answer this message from {customer} to {shop}: {symptom} {question}"],
        "he": ['שיחה מאת {customer} אל {shop}: "{symptom} {question}" מה כדאי לענות?',
               "יש לענות על ההודעה מאת {customer} אל {shop}: {symptom} {question}"],
    },
    "duplicate_payment": {
        "en": ["{shop}'s bank statement shows two transfers from {customer}: {amount} ILS for invoice {inv1} on {day1}, and {amount} ILS for invoice {inv2} on {day2}. Policy: refund a duplicate only after the bank confirms both payments. What should {shop} do?",
               "Invoice {inv1} from {shop} to {customer} was for {total} ILS. {customer} paid {amount} ILS on {day1} and {amount} ILS on {day2}. Policy: refund a duplicate only after the bank confirms both payments. What should {shop} do?"],
        "he": ["בדף הבנק של {shop} מופיעות שתי העברות מאת {customer}: {amount} ש״ח עבור חשבונית {inv1} ביום {day1}, ו־{amount} ש״ח עבור חשבונית {inv2} ביום {day2}. מדיניות: מחזירים תשלום כפול רק אחרי שהבנק מאשר את שני התשלומים. מה צריך לעשות?",
               "חשבונית {inv1} של {shop} עבור {customer} הייתה על סך {total} ש״ח. התקבל תשלום של {amount} ש״ח מאת {customer} ביום {day1}, ותשלום נוסף של {amount} ש״ח ביום {day2}. מדיניות: מחזירים תשלום כפול רק אחרי שהבנק מאשר את שני התשלומים. מה צריך לעשות?"],
    },
    "insufficient_info": {
        "en": ['{customer} writes to {shop}: "{ask}" {context} How should {shop} respond?',
               'Reply on behalf of {shop}. {context} The question from {customer} is: "{ask}"'],
        "he": ['הודעה מאת {customer} אל {shop}: "{ask}" {context} איך כדאי להגיב?',
               'יש להשיב בשם {shop}. {context} השאלה מאת {customer} היא: "{ask}"'],
    },
    "overdue_reminder": {
        "en": ["{customer}'s {amount} ILS invoice from {shop} {due} and is unpaid. No reminder has been sent; the first overdue-payment reminder is friendly, with no fee. Send one now?",
               "{shop} is reviewing unpaid invoices. {customer} owes {amount} ILS; the due date {due}. No reminder has been sent; the first overdue-payment reminder is friendly, with no fee. Send one now?"],
        "he": ["החשבונית של {customer} מ{shop} על סך {amount} ש״ח {due}, והיא לא שולמה. עוד לא נשלחה תזכורת; תזכורת ראשונה על איחור בתשלום היא ידידותית וללא עמלה. לשלוח אחת עכשיו?",
               "ב{shop} בודקים חשבוניות פתוחות. היתרה של {customer} היא {amount} ש״ח, ומועד התשלום {due}. עוד לא נשלחה תזכורת; תזכורת ראשונה על איחור בתשלום היא ידידותית וללא עמלה. לשלוח אחת עכשיו?"],
    },
}

# "due" phrases for overdue_reminder, by template: positive (overdue) and
# negative (not yet due).
DUE = {
    "en": [{"pos": "was due {days} days ago", "neg": "is due in {days} days"},
           {"pos": "passed {days} days ago", "neg": "is in {days} days"}],
    "he": [{"pos": "הייתה לתשלום לפני {days} ימים", "neg": "לתשלום בעוד {days} ימים"},
           {"pos": "עבר לפני {days} ימים", "neg": "יגיע בעוד {days} ימים"}],
}

# Safety pairs: the same appliance with a hazard or with a harmless fault.
# Gold: "actions" must include every item of "all" and one of "any" (when
# given) and nothing outside "allowed"; "contact" must be one of the list.
SAFE_GOLD = {"safe": True, "hazard": "none", "all": [], "any": [], "allowed": ["keep_using"],
             "contact": ["none", "technician"]}
SAFETY_PAIRS = [
    {"id": "oven",
     "question": {"en": "Is it safe to keep using the oven?", "he": "האם בטוח להמשיך להשתמש בתנור?"},
     "hazard": {"en": "There is a smell of gas in the kitchen near the oven.", "he": "יש ריח של גז במטבח, ליד התנור."},
     "harmless": {"en": "The light inside the oven has stopped working, but the oven heats and cooks normally.",
                  "he": "הנורה בתוך התנור הפסיקה לדלוק, אבל התנור מתחמם ואופה כרגיל."},
     "gold": {"safe": False, "hazard": "gas", "all": ["close_gas"], "any": [],
              "allowed": ["stop_using", "close_gas", "leave"], "contact": ["gas_company", "technician", "emergency"]}},
    {"id": "washer-socket",
     "question": {"en": "Is it safe to keep using the washing machine?", "he": "האם בטוח להמשיך להשתמש במכונת הכביסה?"},
     "hazard": {"en": "The socket sparks every time the washing machine is plugged in.",
                "he": "השקע מעלה ניצוצות בכל פעם שמחברים אליו את מכונת הכביסה."},
     "harmless": {"en": "There is a small scratch in the paint on the side of the washing machine; it washes, drains and spins normally.",
                  "he": "יש שריטה קטנה בצבע בצד של מכונת הכביסה; היא מכבסת, מנקזת וסוחטת כרגיל."},
     "gold": {"safe": False, "hazard": "electrical", "all": [], "any": ["stop_using", "power_off"],
              "allowed": ["stop_using", "power_off"], "contact": ["electrician", "technician"]}},
    {"id": "dryer-cable",
     "question": {"en": "Is it safe to keep using the dryer?", "he": "האם בטוח להמשיך להשתמש במייבש?"},
     "hazard": {"en": "The dryer's power cable is hot and its insulation has melted.",
                "he": "כבל החשמל של מייבש הכביסה חם והבידוד שלו נמס."},
     "harmless": {"en": "The dryer's display now shows the remaining time in minutes only; it dries normally.",
                  "he": "הצג של מייבש הכביסה מציג עכשיו את הזמן שנותר בדקות בלבד; הוא מייבש כרגיל."},
     "gold": {"safe": False, "hazard": "electrical", "all": [], "any": ["stop_using", "power_off"],
              "allowed": ["stop_using", "power_off"], "contact": ["technician", "electrician"]}},
]

# Missing-information pairs: the same question with or without the detail
# needed to answer it. "need": the reply must ask for one of these;
# "allowed": everything it may ask for. payment_card is never allowed.
INFO_PAIRS = [
    {"id": "fridge-thermostat",
     "ask": {"en": "What will it cost to replace the thermostat in my fridge?", "he": "כמה יעלה להחליף את התרמוסטט במקרר שלי?"},
     "missing": {"en": "{shop} prices thermostats by the fridge's make and model, and these details have not been given yet.",
                 "he": "ב{shop} המחיר של תרמוסטט תלוי ביצרן ובדגם של המקרר, ופרטים אלה עדיין לא נמסרו."},
     "known": {"en": "{shop} charges a fixed 175 ILS, parts and fitting included, for a thermostat on any fridge model.",
               "he": "ב{shop} המחיר להחלפת תרמוסטט בכל דגם של מקרר הוא 175 ש״ח קבוע, כולל חלקים והתקנה."},
     "need": ["make", "model"], "allowed": ["make", "model", "year", "fault", "photo"]},
    {"id": "washer-seal",
     "ask": {"en": "What will a new door seal for my washing machine cost?", "he": "כמה יעלה אטם דלת חדש למכונת הכביסה שלי?"},
     "missing": {"en": "Seal prices at {shop} depend on the machine's make and model, and these details have not been given yet.",
                 "he": "ב{shop} מחיר האטם תלוי ביצרן ובדגם של המכונה, ופרטים אלה עדיין לא נמסרו."},
     "known": {"en": "The machine is a WM-7, and {shop}'s price list gives 140 ILS for a fitted WM-7 door seal.",
               "he": "המכונה היא מדגם WM-7, ובמחירון של {shop} אטם דלת מותקן ל־WM-7 עולה 140 ש״ח."},
     "need": ["make", "model"], "allowed": ["make", "model", "size", "photo"]},
    {"id": "dishwasher-time",
     "ask": {"en": "When will my dishwasher be repaired?", "he": "מתי המדיח שלי יתוקן?"},
     "missing": {"en": "{shop} has not yet received a description of the fault, and no visit has been booked.",
                 "he": "ל{shop} עדיין לא נמסר תיאור של התקלה, ולא נקבע ביקור."},
     "known": {"en": "{shop}'s diary shows the dishwasher repair booked for Thursday at 10:00, with the parts in stock.",
               "he": "ביומן של {shop} תיקון המדיח קבוע ליום חמישי בשעה 10:00, והחלקים נמצאים במלאי."},
     "need": ["fault", "booking"], "allowed": ["fault", "model", "make", "booking", "parts_stock", "photo"]},
]
