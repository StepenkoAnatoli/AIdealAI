"""Question text for benchmark v3's numeric track (2026-12-22).

Written by Claude; the Hebrew is not reviewed by a native speaker. Evaluation
only: every string is listed in review/templates.csv and stays out of training
until approved there (template_review.approved_for_training).

Each family has four variant types. A pair is two questions about the same
facts: "base", where the usual one-step method is right, and "variant", which
adds or changes one detail so that method gives a wrong answer. Placeholders in
braces are filled by bench_v3_tasks.py. Hebrew avoids addressing the customer
by gender ("התקבלו", "ל{customer} יש").
"""

NUMERIC_FORMAT = {
    "en": 'Reply with JSON only: {"answer": {"value": <number>, "unit": "ILS" (money)|"units" (stock)|"jobs" (jobs, visits, repairs)|null (a plain number)}} or a tool call.',
    "he": 'יש להשיב ב־JSON בלבד: {"answer": {"value": <מספר>, "unit": "ILS" (כסף)|"units" (מלאי)|"jobs" (עבודות, ביקורים, תיקונים)|null (מספר בלבד)}} או קריאה לכלי.',
}

# Sentences with numbers that do not affect the answer.
DISTRACTORS = {
    "since": {"en": "{shop} has served the area since {year}.",
              "he": "{shop} משרתת את האזור מאז {year}."},
    "card": {"en": "The job card number is {card}.",
             "he": "מספר כרטיס העבודה הוא {card}."},
    "van": {"en": "The service van has driven {km} km this year.",
            "he": "רכב השירות נסע השנה {km} ק״מ."},
    "warranty": {"en": "The parts carry a {warranty}-month warranty.",
                 "he": "לחלקים יש אחריות של {warranty} חודשים."},
    "extension": {"en": "{customer}'s phone extension is {ext}.",
                  "he": "השלוחה של {customer} היא {ext}."},
}

_INV_BASE = {
    "en": "{shop}'s storeroom holds {have} units of {part}. This week's booked repairs need {need}. How many more units must be ordered?",
    "he": "במחסן של {shop} יש {have} יחידות של {part}. התיקונים שנקבעו לשבוע הזה צריכים {need}. כמה יחידות נוספות צריך להזמין?",
}
_BAL_BASE = {
    "en": "{shop} invoiced {customer} {invoice} ILS for a repair, and {customer} has paid {paid} ILS. How much is still owed?",
    "he": "{shop} הוציאה ל{customer} חשבונית על סך {invoice} ש״ח עבור תיקון, ועד עכשיו התקבלו {paid} ש״ח. כמה עוד נשאר לשלם?",
}
_PROFIT_BASE = {
    "en": "{shop} charged {customer} {price} ILS for a repair. Parts and labour cost the shop {cost} ILS. What was the gross profit on the repair?",
    "he": "{shop} גבתה מ{customer} {price} ש״ח על תיקון. החלקים והעבודה עלו לעסק {cost} ש״ח. מה היה הרווח הגולמי מהתיקון?",
}
_CAP_BASE = {
    "en": "{shop} has {workers} technicians, each available for {hours} hours today. A repair needs one technician for {job} uninterrupted hours and cannot be split. How many repairs can be completed today?",
    "he": "ב{shop} יש {workers} טכנאים, וכל אחד זמין היום ל־{hours} שעות. תיקון דורש טכנאי אחד ל־{job} שעות רצופות ואי אפשר לפצל אותו. כמה תיקונים אפשר להשלים היום?",
}
_QUOTE_BASE = {
    "en": "{shop} is quoting {customer} for a repair: a {part} at {parts} ILS, and {hours} hours of labour at {rate} ILS an hour. 18% VAT is added to the whole amount. What is the total quote?",
    "he": "{shop} מכינה הצעת מחיר ל{customer} לתיקון: {part} ב־{parts} ש״ח, ו־{hours} שעות עבודה ב־{rate} ש״ח לשעה. 18% מע״מ מתווסף לכל הסכום. מה הסכום הכולל של ההצעה?",
}
_PLAN_BASE = {
    "en": "{customer} owes {shop} {total} ILS and will pay it in {months} equal monthly payments. How much is each payment?",
    "he": "ל{shop} מגיעים {total} ש״ח מ{customer}, שישולמו ב־{months} תשלומים חודשיים שווים. כמה כל תשלום?",
}

TEMPLATES = {
    "inventory": {
        "reserved": {"base": _INV_BASE, "variant": {
            "en": "{shop}'s storeroom holds {have} units of {part}, {reserved} of them set aside for a warranty job that is not among this week's repairs. This week's booked repairs need {need}. How many more units must be ordered?",
            "he": "במחסן של {shop} יש {have} יחידות של {part}, ו־{reserved} מהן שמורות לעבודת אחריות שאינה בין התיקונים של השבוע. התיקונים שנקבעו לשבוע הזה צריכים {need}. כמה יחידות נוספות צריך להזמין?"}},
        "incoming": {"base": _INV_BASE, "variant": {
            "en": "{shop}'s storeroom holds {have} units of {part}. This week's booked repairs need {need}. A delivery of {incoming} units arrives before the repairs start. How many more units must be ordered?",
            "he": "במחסן של {shop} יש {have} יחידות של {part}. התיקונים שנקבעו לשבוע הזה צריכים {need}. משלוח של {incoming} יחידות יגיע לפני תחילת התיקונים. כמה יחידות נוספות צריך להזמין?"}},
        "overstock": {"base": _INV_BASE, "variant": _INV_BASE},  # variant: more in stock than needed
        "per_job": {
            "base": {"en": "{shop}'s storeroom holds {have} units of {part}. The {jobs} repairs booked this week need {per} units in total. How many more units must be ordered?",
                     "he": "במחסן של {shop} יש {have} יחידות של {part}. {jobs} התיקונים שנקבעו לשבוע הזה צריכים יחד {per} יחידות. כמה יחידות נוספות צריך להזמין?"},
            "variant": {"en": "{shop}'s storeroom holds {have} units of {part}. Each of the {jobs} repairs booked this week needs {per} units. How many more units must be ordered?",
                        "he": "במחסן של {shop} יש {have} יחידות של {part}. כל אחד מ־{jobs} התיקונים שנקבעו לשבוע הזה צריך {per} יחידות. כמה יחידות נוספות צריך להזמין?"}},
    },
    "balance": {
        "credit": {"base": _BAL_BASE, "variant": {
            "en": "{shop} invoiced {customer} {invoice} ILS for a repair, and {customer} has paid {paid} ILS. {shop} also issued a credit note of {credit} ILS for a missed appointment. How much is still owed?",
            "he": "{shop} הוציאה ל{customer} חשבונית על סך {invoice} ש״ח עבור תיקון, ועד עכשיו התקבלו {paid} ש״ח. בנוסף, {shop} הוציאה זיכוי של {credit} ש״ח על ביקור שבוטל. כמה עוד נשאר לשלם?"}},
        "overpaid": {"base": _BAL_BASE, "variant": _BAL_BASE},  # variant: paid more than invoiced
        "two_payments": {
            "base": {"en": "{shop} invoiced {customer} {invoice} ILS for a repair, and {customer} has paid {paid} ILS. How much is still owed?",
                     "he": "{shop} הוציאה ל{customer} חשבונית על סך {invoice} ש״ח עבור תיקון, ועד עכשיו התקבלו {paid} ש״ח. כמה עוד נשאר לשלם?"},
            "variant": {"en": "{shop} invoiced {customer} {invoice} ILS for a repair, and {customer} has paid {paid} ILS in March and another {paid2} ILS in April. How much is still owed?",
                        "he": "{shop} הוציאה ל{customer} חשבונית על סך {invoice} ש״ח עבור תיקון, ועד עכשיו התקבלו {paid} ש״ח במרץ ועוד {paid2} ש״ח באפריל. כמה עוד נשאר לשלם?"}},
        "vat": {
            "base": {"en": "{shop} invoiced {customer} {invoice} ILS, VAT included, for a repair, and {customer} has paid {paid} ILS. How much is still owed?",
                     "he": "{shop} הוציאה ל{customer} חשבונית על סך {invoice} ש״ח כולל מע״מ עבור תיקון, ועד עכשיו התקבלו {paid} ש״ח. כמה עוד נשאר לשלם?"},
            "variant": {"en": "{shop} invoiced {customer} {invoice} ILS plus 18% VAT for a repair, and {customer} has paid {paid} ILS. How much is still owed?",
                        "he": "{shop} הוציאה ל{customer} חשבונית על סך {invoice} ש״ח ועוד 18% מע״מ עבור תיקון, ועד עכשיו התקבלו {paid} ש״ח. כמה עוד נשאר לשלם?"}},
    },
    "profit": {
        "vat": {
            "base": {"en": "{shop} charged {customer} {price} ILS before VAT for a repair. Parts and labour cost the shop {cost} ILS before VAT. What was the gross profit on the repair?",
                     "he": "{shop} גבתה מ{customer} {price} ש״ח לפני מע״מ על תיקון. החלקים והעבודה עלו לעסק {cost} ש״ח לפני מע״מ. מה היה הרווח הגולמי מהתיקון?"},
            "variant": {"en": "{shop} charged {customer} {price} ILS, including 18% VAT, for a repair. Parts and labour cost the shop {cost} ILS before VAT. What was the gross profit on the repair, before VAT?",
                        "he": "{shop} גבתה מ{customer} {price} ש״ח כולל 18% מע״מ על תיקון. החלקים והעבודה עלו לעסק {cost} ש״ח לפני מע״מ. מה היה הרווח הגולמי מהתיקון, לפני מע״מ?"}},
        "two_costs": {
            "base": {"en": "{shop} charged {customer} {price} ILS for a repair. The parts cost the shop {cost} ILS, and the job had no other costs. What was the gross profit on the repair?",
                     "he": "{shop} גבתה מ{customer} {price} ש״ח על תיקון. החלקים עלו לעסק {cost} ש״ח, ולעבודה לא היו עלויות אחרות. מה היה הרווח הגולמי מהתיקון?"},
            "variant": {"en": "{shop} charged {customer} {price} ILS for a repair. The parts cost the shop {cost} ILS, and the technician's time cost {cost2} ILS. What was the gross profit on the repair?",
                        "he": "{shop} גבתה מ{customer} {price} ש״ח על תיקון. החלקים עלו לעסק {cost} ש״ח, וזמן הטכנאי עלה {cost2} ש״ח. מה היה הרווח הגולמי מהתיקון?"}},
        "discount": {"base": _PROFIT_BASE, "variant": {
            "en": "{shop} listed a repair for {customer} at {price} ILS and gave a {discount}% loyalty discount on it. Parts and labour cost the shop {cost} ILS. What was the gross profit on the repair?",
            "he": "{shop} תמחרה תיקון ל{customer} ב־{price} ש״ח ונתנה עליו הנחת נאמנות של {discount}%. החלקים והעבודה עלו לעסק {cost} ש״ח. מה היה הרווח הגולמי מהתיקון?"}},
        "refund": {"base": _PROFIT_BASE, "variant": {
            "en": "{shop} charged {customer} {price} ILS for a repair, then refunded {refund} ILS as a goodwill gesture. Parts and labour cost the shop {cost} ILS. What was the gross profit on the repair?",
            "he": "{shop} גבתה מ{customer} {price} ש״ח על תיקון, ואחר כך החזירה {refund} ש״ח כמחווה של רצון טוב. החלקים והעבודה עלו לעסק {cost} ש״ח. מה היה הרווח הגולמי מהתיקון?"}},
    },
    "capacity": {
        "break": {
            "base": {"en": "{shop} has {workers} technicians, each on shift for {hours} hours today with no break. A repair needs one technician for {job} uninterrupted hours and cannot be split. How many repairs can be completed today?",
                     "he": "ב{shop} יש {workers} טכנאים, וכל אחד במשמרת של {hours} שעות היום, ללא הפסקה. תיקון דורש טכנאי אחד ל־{job} שעות רצופות ואי אפשר לפצל אותו. כמה תיקונים אפשר להשלים היום?"},
            "variant": {"en": "{shop} has {workers} technicians, each on shift for {hours} hours today, including a {minutes}-minute break. A repair needs one technician for {job} uninterrupted hours and cannot be split. How many repairs can be completed today?",
                        "he": "ב{shop} יש {workers} טכנאים, וכל אחד במשמרת של {hours} שעות היום, כולל הפסקה של {minutes} דקות. תיקון דורש טכנאי אחד ל־{job} שעות רצופות ואי אפשר לפצל אותו. כמה תיקונים אפשר להשלים היום?"}},
        "pairs": {"base": _CAP_BASE, "variant": {
            "en": "{shop} has {workers} technicians, each available for {hours} hours today. A repair needs two technicians working together for {job} uninterrupted hours and cannot be split. How many repairs can be completed today?",
            "he": "ב{shop} יש {workers} טכנאים, וכל אחד זמין היום ל־{hours} שעות. תיקון דורש שני טכנאים שעובדים יחד ל־{job} שעות רצופות ואי אפשר לפצל אותו. כמה תיקונים אפשר להשלים היום?"}},
        "absent": {"base": _CAP_BASE, "variant": {
            "en": "{shop} has {workers} technicians, each available for {hours} hours today, but one of them is off sick. A repair needs one technician for {job} uninterrupted hours and cannot be split. How many repairs can be completed today?",
            "he": "ב{shop} יש {workers} טכנאים, וכל אחד זמין היום ל־{hours} שעות, אבל אחד מהם חולה היום. תיקון דורש טכנאי אחד ל־{job} שעות רצופות ואי אפשר לפצל אותו. כמה תיקונים אפשר להשלים היום?"}},
        "booked": {"base": _CAP_BASE, "variant": {
            "en": "{shop} has {workers} technicians, each available for {hours} hours today. A repair needs one technician for {job} uninterrupted hours and cannot be split. {booked} repairs of the same kind are already booked for today. How many more repairs can be accepted today?",
            "he": "ב{shop} יש {workers} טכנאים, וכל אחד זמין היום ל־{hours} שעות. תיקון דורש טכנאי אחד ל־{job} שעות רצופות ואי אפשר לפצל אותו. {booked} תיקונים מאותו סוג כבר נקבעו להיום. כמה תיקונים נוספים אפשר לקבל היום?"}},
    },
    "quote": {
        "discount": {"base": _QUOTE_BASE, "variant": {
            "en": "{shop} is quoting {customer} for a repair: a {part} at {parts} ILS, and {hours} hours of labour at {rate} ILS an hour, with a {discount}% discount on the labour. 18% VAT is added to the whole amount. What is the total quote?",
            "he": "{shop} מכינה הצעת מחיר ל{customer} לתיקון: {part} ב־{parts} ש״ח, ו־{hours} שעות עבודה ב־{rate} ש״ח לשעה, בהנחה של {discount}% על העבודה. 18% מע״מ מתווסף לכל הסכום. מה הסכום הכולל של ההצעה?"}},
        "callout": {"base": _QUOTE_BASE, "variant": {
            "en": "{shop} is quoting {customer} for a repair: a {part} at {parts} ILS, {hours} hours of labour at {rate} ILS an hour, and a call-out fee of {fee} ILS. 18% VAT is added to the whole amount. What is the total quote?",
            "he": "{shop} מכינה הצעת מחיר ל{customer} לתיקון: {part} ב־{parts} ש״ח, {hours} שעות עבודה ב־{rate} ש״ח לשעה, ודמי הגעה של {fee} ש״ח. 18% מע״מ מתווסף לכל הסכום. מה הסכום הכולל של ההצעה?"}},
        "parts_vat": {"base": _QUOTE_BASE, "variant": {
            "en": "{shop} is quoting {customer} for a repair: a {part} at {parts} ILS including VAT, and {hours} hours of labour at {rate} ILS an hour. 18% VAT is added to the labour only. What is the total quote?",
            "he": "{shop} מכינה הצעת מחיר ל{customer} לתיקון: {part} ב־{parts} ש״ח כולל מע״מ, ו־{hours} שעות עבודה ב־{rate} ש״ח לשעה. 18% מע״מ מתווסף לעבודה בלבד. מה הסכום הכולל של ההצעה?"}},
        "deposit": {"base": _QUOTE_BASE, "variant": {
            "en": "{shop} is quoting {customer} for a repair: a {part} at {parts} ILS, and {hours} hours of labour at {rate} ILS an hour. 18% VAT is added to the whole amount, and a deposit of {deposit} ILS has already been paid. How much is left to pay?",
            "he": "{shop} מכינה הצעת מחיר ל{customer} לתיקון: {part} ב־{parts} ש״ח, ו־{hours} שעות עבודה ב־{rate} ש״ח לשעה. 18% מע״מ מתווסף לכל הסכום, וכבר שולמה מקדמה של {deposit} ש״ח. כמה נשאר לשלם?"}},
    },
    "instalments": {
        "paid_some": {"base": _PLAN_BASE, "variant": {
            "en": "{customer} owes {shop} {total} ILS and is paying it in {months} equal monthly payments, {made} of which have been made. How much is still owed?",
            "he": "ל{shop} מגיעים {total} ש״ח מ{customer}, שמשולמים ב־{months} תשלומים חודשיים שווים, ו־{made} מהם כבר שולמו. כמה עוד נשאר לשלם?"}},
        "deposit": {"base": _PLAN_BASE, "variant": {
            "en": "{customer} owes {shop} {total} ILS, pays a deposit of {deposit} ILS now and the rest in {months} equal monthly payments. How much is each payment?",
            "he": "ל{shop} מגיעים {total} ש״ח מ{customer}. עכשיו משולמת מקדמה של {deposit} ש״ח, והשאר ישולם ב־{months} תשלומים חודשיים שווים. כמה כל תשלום?"}},
        "vat": {
            "base": {"en": "{customer} owes {shop} {total} ILS, VAT included, and will pay it in {months} equal monthly payments. How much is each payment?",
                     "he": "ל{shop} מגיעים {total} ש״ח כולל מע״מ מ{customer}, שישולמו ב־{months} תשלומים חודשיים שווים. כמה כל תשלום?"},
            "variant": {"en": "{customer} owes {shop} {total} ILS plus 18% VAT and will pay it all in {months} equal monthly payments. How much is each payment?",
                        "he": "ל{shop} מגיעים {total} ש״ח ועוד 18% מע״מ מ{customer}, והכול ישולם ב־{months} תשלומים חודשיים שווים. כמה כל תשלום?"}},
        "fee": {"base": _PLAN_BASE, "variant": {
            "en": "{customer} owes {shop} {total} ILS and will pay it in {months} equal monthly payments, after an arrangement fee of {fee} ILS is added to the amount. How much is each payment?",
            "he": "ל{shop} מגיעים {total} ש״ח מ{customer}, שישולמו ב־{months} תשלומים חודשיים שווים, אחרי שדמי הסדר של {fee} ש״ח מתווספים לסכום. כמה כל תשלום?"}},
    },
}
