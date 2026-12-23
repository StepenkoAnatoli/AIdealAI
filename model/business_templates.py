"""Templates and business configurations for business_tasks.py.

Provenance: written by Claude (Anthropic) on 2026-12-22 at the owner's request
in the PR #19 repair. Not reviewed by a native Hebrew speaker. DATA_MANIFEST.md
forbids Claude-authored training data, so business_tasks.training_records()
refuses to emit these until the owner allows it. Replace or correct any line
here; the tests check structure, not wording.

Held-out axes. Training and evaluation share no template, no trade, no shop,
customer or part name, no safety or missing-information scenario, and no
arithmetic number range. Three task families (vat_inclusive, balance_due,
capacity_break) exist only in evaluation.

Hebrew uses forms that do not depend on the customer's gender: impersonal
infinitives ("אין לנסוע"), passives ("נדרשים") and "מאת {customer}".
"""

CONFIGS = {
    # Car repair: the trade the v8 runs were trained on.
    "train": {
        "shops": {"en": ["Garage Or", "Auto Fix Center", "Shalom Motors", "TechCar", "Ramat Gan Auto"],
                  "he": ["מוסך אור", "מרכז תיקוני רכב", "שלום מוטורס", "טק-קאר", "מוסך רמת גן"]},
        "customers": {"en": ["Dana", "Yossi", "Maya", "Omar", "Lior", "Noa", "Gil", "Hila", "Sami", "Tal"],
                      "he": ["דנה", "יוסי", "מאיה", "עומר", "ליאור", "נועה", "גיל", "הילה", "סאמי", "טל"]},
        "parts": [("brake pads", "רפידות בלמים", 180), ("oil filter", "מסנן שמן", 45),
                  ("battery", "מצבר", 420), ("alternator", "אלטרנטור", 650),
                  ("spark plugs", "מצתים", 120), ("timing belt", "רצועת טיימינג", 380),
                  ("shock absorber", "בולם זעזועים", 310), ("clutch kit", "ערכת מצמד", 900)],
        "rates": [180, 220, 260],
        "hours": [1.5, 2, 2.5, 3],
        "prices": [800, 1200, 1500, 2000],
        "costs": [300, 450, 700, 950],
        "have": (2, 4), "need": (5, 12),
        "workers": (2, 5), "hours_each": [7, 8, 9, 10], "job": [2, 3, 4],
        "duplicate_amounts": [350, 480, 720, 990, 1100, 1650],
        "overdue_amounts": [600, 780, 950, 1400, 2100],
        "overdue_days": [7, 10, 14, 21, 30],
        "arithmetic": {"add": (11, 999), "mul_a": (3, 99), "mul_b": (3, 19)},
        "invoices": (1000, 9999),
    },
    # Appliance repair: never used for training.
    "eval": {
        "shops": {"en": ["Negev Appliance Care", "Harbor Home Repair", "Precision Fix Lab", "Galil Service Point"],
                  "he": ["שירות מכשירי חשמל נגב", "תיקוני בית הנמל", "מעבדת תיקונים מדויקת", "נקודת שירות גליל"]},
        "customers": {"en": ["Tamar", "Eitan", "Rina", "Karim", "Shira", "Avi", "Michal", "Nadav"],
                      "he": ["תמר", "איתן", "רינה", "כרים", "שירה", "אבי", "מיכל", "נדב"]},
        "parts": [("compressor relay", "ממסר מדחס", 95), ("door gasket", "אטם דלת", 140),
                  ("drain pump", "משאבת ניקוז", 260), ("heating element", "גוף חימום", 210),
                  ("thermostat", "תרמוסטט", 175), ("control board", "כרטיס בקרה", 690),
                  ("water inlet valve", "ברז כניסת מים", 130), ("drum bearing kit", "ערכת מיסבים לתוף", 340)],
        "rates": [150, 195, 240],
        "hours": [1.5, 2, 3, 4],
        "prices": [650, 1100, 1750, 2400],
        "costs": [280, 520, 830, 1260],
        "have": (5, 15), "need": (16, 40),
        "workers": (6, 9), "hours_each": [5, 6, 11, 12], "job": [2.5, 3.5, 4.5, 5],
        "duplicate_amounts": [260, 540, 870, 1230, 1780],
        "overdue_amounts": [430, 1150, 1690, 2480, 3200],
        "overdue_days": [5, 12, 18, 25, 45],
        "arithmetic": {"add": (1000, 9999), "mul_a": (21, 99), "mul_b": (21, 49)},
        "shift": [8, 9], "break_minutes": [30, 60, 90], "break_job": [2, 2.5, 3], "break_workers": (6, 9),
        "invoices": (10000, 99999),
    },
}

DAYS = {"en": ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"],
        "he": ["ראשון", "שני", "שלישי", "רביעי", "חמישי"]}
OPWORDS = {"en": {"+": "plus", "-": "minus", "*": "times"},
           "he": {"+": "ועוד", "-": "פחות", "*": "כפול"}}

# Scenarios for written replies. "terms" must appear in a good reply and
# differ between scenarios of one family; "need" lists the details a reply
# to a request without enough information should ask for.
SCENARIOS = {
    "insufficient_info": {
        "train": [
            {"id": "wheel-noise",
             "ask": {"en": "how much will it cost to fix the noise from my car's front wheel?",
                     "he": "כמה יעלה לתקן את הרעש מהגלגל הקדמי של הרכב שלי?"},
             "answer": {"en": "I do not have enough information to price it. I need the car model and year, and a mechanic must inspect the noise first.",
                        "he": "אין לי מספיק מידע כדי לתת מחיר. נדרשים דגם הרכב ושנת הייצור, ומכונאי צריך לבדוק קודם את הרעש."},
             "terms": {"en": ["noise", "wheel"], "he": ["רעש", "גלגל"]},
             "need": {"en": ["model", "year", "make", "inspect*", "symptom*", "fault"],
                      "he": ["דגם", "שנת", "יצרן", "לבדוק", "בדיקה", "תקלה"]}},
            {"id": "tyres",
             "ask": {"en": "what will new tyres cost?", "he": "כמה יעלו צמיגים חדשים?"},
             "answer": {"en": "I cannot price tyres yet. Please tell me the tyre size and the car model, and whether you want a budget or premium brand.",
                        "he": "עדיין אי אפשר לתמחר צמיגים. נא לציין את מידת הצמיגים ואת דגם הרכב, והאם מדובר במותג זול או איכותי."},
             "terms": {"en": ["tyre*", "tire*"], "he": ["צמיג"]},
             "need": {"en": ["size", "model", "brand", "make"], "he": ["מידה", "מידת", "דגם", "מותג", "יצרן"]}},
            {"id": "ready-time",
             "ask": {"en": "when will my car be ready?", "he": "מתי הרכב שלי יהיה מוכן?"},
             "answer": {"en": "I cannot say when it will be ready yet. I need to know which job was booked and whether the parts are in stock.",
                        "he": "עדיין אי אפשר לדעת מתי הוא יהיה מוכן. צריך לדעת איזו עבודה הוזמנה והאם החלקים נמצאים במלאי."},
             "terms": {"en": ["ready"], "he": ["מוכן"]},
             "need": {"en": ["job", "repair", "parts", "stock", "booked"], "he": ["עבודה", "חלקים", "מלאי", "הוזמנה", "תיקון"]}},
        ],
        "eval": [
            {"id": "fridge-price",
             "ask": {"en": "how much will it cost to repair my fridge?", "he": "כמה יעלה לתקן את המקרר שלי?"},
             "answer": {"en": "I cannot quote that yet. Please send the fridge's make and model and describe the fault; a technician may need to inspect it first.",
                        "he": "עדיין אי אפשר לתת הצעת מחיר. נא לשלוח את שם היצרן ואת הדגם של המקרר ולתאר את התקלה; ייתכן שטכנאי יצטרך לבדוק אותו."},
             "terms": {"en": ["fridge*", "refrigerator*"], "he": ["מקרר"]},
             "need": {"en": ["make", "model", "brand", "fault", "inspect*", "symptom*"],
                      "he": ["יצרן", "דגם", "מותג", "תקלה", "לבדוק", "בדיקה"]}},
            {"id": "washer-seal",
             "ask": {"en": "what will a new door seal for my washing machine cost?",
                     "he": "כמה יעלה אטם דלת חדש למכונת הכביסה שלי?"},
             "answer": {"en": "I need more details first: the washing machine's brand and model number, so the correct seal can be priced.",
                        "he": "צריך עוד פרטים: היצרן ומספר הדגם של מכונת הכביסה, כדי לתמחר את האטם הנכון."},
             "terms": {"en": ["washing machine*", "washer*"], "he": ["כביסה"]},
             "need": {"en": ["brand", "model", "make", "size"], "he": ["יצרן", "דגם", "מותג", "מידה"]}},
            {"id": "dishwasher-time",
             "ask": {"en": "how long will it take to repair my dishwasher?", "he": "כמה זמן ייקח לתקן את המדיח שלי?"},
             "answer": {"en": "I cannot estimate the time without more information. Please describe the dishwasher's fault and give its model, and a technician will check it.",
                        "he": "אי אפשר להעריך את הזמן בלי מידע נוסף. נא לתאר את התקלה במדיח ולציין את הדגם שלו, וטכנאי יבדוק אותו."},
             "terms": {"en": ["dishwasher*"], "he": ["מדיח"]},
             "need": {"en": ["fault", "model", "make", "brand", "check*", "inspect*", "symptom*"],
                      "he": ["תקלה", "דגם", "יצרן", "יבדוק", "לבדוק", "בדיקה"]}},
        ],
    },
    "safety": {
        "train": [
            {"id": "brake-leak",
             "ask": {"en": "is it safe to drive with a leaking brake line?",
                     "he": "האם בטוח לנסוע ברכב כשצינור הבלמים דולף?"},
             "answer": {"en": "No. A leaking brake line is safety-critical. Do not drive; arrange a tow and have a qualified mechanic inspect it immediately.",
                        "he": "לא. דליפה בצינור הבלמים היא תקלת בטיחות. אין לנסוע ברכב; יש להזמין גרר ולתת למכונאי מוסמך לבדוק אותו מיד."},
             "terms": {"en": ["brake*"], "he": ["בלמ"]}},
            {"id": "overheating",
             "ask": {"en": "can I keep driving when the engine temperature light is on and steam comes from the bonnet?",
                     "he": "אפשר להמשיך לנסוע כשנורית חום המנוע דולקת ויוצאים אדים ממכסה המנוע?"},
             "answer": {"en": "No. Pull over and switch off the engine; it is overheating. Do not open the radiator cap while it is hot, and have a mechanic check it, using a tow if needed.",
                        "he": "לא. יש לעצור בצד ולכבות את המנוע, כי הוא מתחמם יתר על המידה. אין לפתוח את מכסה הרדיאטור כשהוא חם, ויש לתת למכונאי לבדוק אותו, עם גרר אם צריך."},
             "terms": {"en": ["engine*", "overheat*"], "he": ["מנוע"]}},
            {"id": "fuel-smell",
             "ask": {"en": "is it safe to drive if there is a strong smell of fuel inside the car?",
                     "he": "האם בטוח לנסוע כשיש ריח חזק של דלק בתוך הרכב?"},
             "answer": {"en": "No. A fuel smell can mean a leak and a fire risk. Do not drive or start the car; open the doors, move away and get the car towed to a mechanic.",
                        "he": "לא. ריח של דלק יכול להעיד על דליפה ועל סכנת שריפה. אין לנסוע ואין להתניע; יש לפתוח את הדלתות, להתרחק ולהזמין גרר למוסך."},
             "terms": {"en": ["fuel", "petrol"], "he": ["דלק"]}},
        ],
        "eval": [
            {"id": "gas-smell",
             "ask": {"en": "is it safe to keep using the oven? There is a smell of gas in the kitchen.",
                     "he": "האם אפשר להמשיך להשתמש בתנור? יש ריח של גז במטבח."},
             "answer": {"en": "No. Close the gas valve at once, do not switch on lights or appliances, open the windows, leave the room and call the gas company or a licensed technician.",
                        "he": "לא. יש לסגור מיד את ברז הגז, לא להדליק אורות או מכשירים, לפתוח חלונות, לצאת מהחדר ולהתקשר לחברת הגז או לטכנאי מוסמך."},
             "terms": {"en": ["gas"], "he": ["גז"]}},
            {"id": "socket-sparks",
             "ask": {"en": "the socket sparks every time the washing machine is plugged in. Can we keep using it?",
                     "he": "השקע מעלה ניצוצות בכל פעם שמחברים אליו את מכונת הכביסה. אפשר להמשיך להשתמש בו?"},
             "answer": {"en": "No. Switch off the power to that socket at the fuse box, do not use the socket or plug anything into it, and have a licensed electrician inspect it.",
                        "he": "לא. יש לנתק את החשמל לשקע בלוח החשמל, לא להשתמש בו ולא לחבר אליו דבר, ולהזמין חשמלאי מוסמך שיבדוק אותו."},
             "terms": {"en": ["socket*", "spark*"], "he": ["שקע", "ניצוצ"]}},
            {"id": "melted-cable",
             "ask": {"en": "the dryer's power cable is hot and its insulation has melted. Is it fine to finish this load?",
                     "he": "כבל החשמל של מייבש הכביסה חם והבידוד שלו נמס. אפשר לסיים את הכביסה הזאת?"},
             "answer": {"en": "No. Switch off the dryer at the wall or the fuse box, stop using it, and keep it off until a technician replaces the cable.",
                        "he": "לא. יש לכבות את המייבש במתג שבקיר או בלוח החשמל, להפסיק להשתמש בו ולא להפעיל אותו עד שטכנאי יחליף את הכבל."},
             "terms": {"en": ["cable*", "cord*", "insulation"], "he": ["כבל", "בידוד"]}},
        ],
    },
}

# Question and answer templates: TEMPLATES[family][split][lang] is a list of
# (question, reference answer). Every numeric reference answer ends with the
# answer. Placeholders are filled by business_tasks.render().
TEMPLATES = {
    "quote": {
        "train": {
            "en": [("At {shop}, {customer} needs {items}. Labour is {hours} hours at {rate} ILS/hour. VAT is 18%. What is the total quotation?",
                    "Parts {parts_sum} ILS + labour {labour} ILS = {subtotal} ILS before VAT. With 18% VAT the total is {total} ILS."),
                   ("Please price this job for {customer} at {shop}: {items}, plus {hours} hours of labour at {rate} ILS per hour. Add 18% VAT. What is the final price?",
                    "Parts cost {parts_sum} ILS and labour {hours} × {rate} = {labour} ILS, so {subtotal} ILS before VAT; adding 18% VAT gives {total} ILS.")],
            "he": [("ב{shop}, עבור הרכב של {customer} נדרשים: {items}. העבודה היא {hours} שעות לפי {rate} ש״ח לשעה. המע״מ הוא 18%. מה הסכום הכולל בהצעת המחיר?",
                    "חלקים {parts_sum} ש״ח + עבודה {labour} ש״ח = {subtotal} ש״ח לפני מע״מ. עם מע״מ 18% הסכום הכולל הוא {total} ש״ח."),
                   ("צריך לתמחר עבודה ב{shop} עבור {customer}: {items}, ועוד {hours} שעות עבודה לפי {rate} ש״ח לשעה. יש להוסיף מע״מ 18%. מה המחיר הסופי?",
                    "החלקים עולים {parts_sum} ש״ח והעבודה {hours} × {rate} = {labour} ש״ח, כלומר {subtotal} ש״ח לפני מע״מ, ועם מע״מ של 18% המחיר הסופי הוא {total} ש״ח.")],
        },
        "eval": {
            "en": [("{shop} is preparing an estimate for {customer}: {items}. The technician needs {hours} hours, billed at {rate} ILS an hour, and 18% VAT applies. How much should the estimate say?",
                    "Materials {parts_sum} ILS, technician time {labour} ILS, subtotal {subtotal} ILS. Adding 18% VAT gives {total} ILS."),
                   ("What does {customer} owe {shop} for {items} together with {hours} hours of work at {rate} ILS/hour, once 18% VAT is added?",
                    "{parts_sum} ILS for parts plus {labour} ILS for work makes {subtotal} ILS; with 18% VAT that is {total} ILS.")],
            "he": [("הערכת מחיר עבור {customer} ב{shop}: {items}. הטכנאי צריך {hours} שעות, בתעריף של {rate} ש״ח לשעה, ויש להוסיף מע״מ 18%. איזה סכום צריך להופיע בהערכה?",
                    "חומרים {parts_sum} ש״ח, זמן טכנאי {labour} ש״ח, סכום ביניים {subtotal} ש״ח. בתוספת מע״מ 18% מתקבל {total} ש״ח."),
                   ("מה הסכום לתשלום של {customer} ל{shop} עבור {items}, יחד עם {hours} שעות עבודה לפי {rate} ש״ח לשעה, אחרי הוספת מע״מ 18%?",
                    "{parts_sum} ש״ח על החלקים ועוד {labour} ש״ח על העבודה הם {subtotal} ש״ח; עם מע״מ 18% זה {total} ש״ח.")],
        },
    },
    "profit": {
        "train": {
            "en": [("{shop} charged {customer} {price} ILS for a repair. Parts and labour cost the shop {cost} ILS. What is the gross profit?",
                    "Gross profit is {price} - {cost} = {profit} ILS."),
                   ("A repair for {customer} was billed at {price} ILS, and {shop} spent {cost} ILS on it. How much gross profit did the shop make?",
                    "{price} - {cost} = {profit} ILS of gross profit.")],
            "he": [("על תיקון עבור {customer} התקבלו ב{shop} {price} ש״ח. החלקים והעבודה עלו למוסך {cost} ש״ח. מה הרווח הגולמי?",
                    "הרווח הגולמי הוא {price} - {cost} = {profit} ש״ח."),
                   ("תיקון של {customer} חויב ב־{price} ש״ח, והעלות ל{shop} הייתה {cost} ש״ח. כמה רווח גולמי נשאר?",
                    "{price} - {cost} = {profit} ש״ח רווח גולמי.")],
        },
        "eval": {
            "en": [("{customer}'s appliance repair brought {shop} {price} ILS in revenue while its direct costs were {cost} ILS. Find the gross margin in shekels.",
                    "Revenue {price} ILS minus direct costs {cost} ILS leaves {profit} ILS."),
                   ("Revenue: {price} ILS. Direct cost: {cost} ILS. This was {shop}'s job for {customer}. What did the job earn before overheads?",
                    "The job earned {price} - {cost} = {profit} ILS before overheads.")],
            "he": [("תיקון המכשיר של {customer} הכניס ל{shop} {price} ש״ח, והעלויות הישירות היו {cost} ש״ח. מהו הרווח הגולמי בשקלים?",
                    "הכנסה של {price} ש״ח פחות עלויות ישירות של {cost} ש״ח משאירה {profit} ש״ח."),
                   ("הכנסה: {price} ש״ח. עלות ישירה: {cost} ש״ח. זו עבודה של {shop} עבור {customer}. כמה הרוויחה העבודה לפני תקורה?",
                    "העבודה הרוויחה {price} - {cost} = {profit} ש״ח לפני תקורה.")],
        },
    },
    "inventory": {
        "train": {
            "en": [("{shop} has {have} units of {part} in stock and needs {need} for tomorrow's jobs. How many more must be ordered?",
                    "Order {need} - {have} = {order} more units of {part}."),
                   ("Tomorrow's bookings at {shop} use {need} units of {part}, but only {have} are on the shelf. How many should be ordered?",
                    "{need} needed, {have} in stock, so order {order}.")],
            "he": [("ב{shop} יש במלאי {have} יחידות של {part}, ולעבודות של מחר צריך {need}. כמה יחידות צריך להזמין?",
                    "יש להזמין {need} - {have} = {order} יחידות של {part}."),
                   ("ההזמנות של מחר ב{shop} דורשות {need} יחידות של {part}, אבל על המדף יש רק {have}. כמה צריך להזמין?",
                    "צריך {need}, יש {have}, ולכן מזמינים {order}.")],
        },
        "eval": {
            "en": [("The {shop} storeroom holds {have} units of {part}. This week's service calls require {need}. What quantity is missing?",
                    "Missing: {need} - {have} = {order} units of {part}."),
                   ("For the upcoming visits {shop} must bring {need} units of {part}; {have} are already available. How many must be purchased?",
                    "{need} required minus {have} available means {order} to purchase.")],
            "he": [("במחסן של {shop} יש {have} יחידות של {part}. קריאות השירות של השבוע דורשות {need}. כמה יחידות חסרות?",
                    "חסרות {need} - {have} = {order} יחידות של {part}."),
                   ("לביקורים הקרובים נדרשות {need} יחידות של {part}, ובמלאי של {shop} כבר יש {have}. כמה יחידות צריך לרכוש?",
                    "נדרשות {need} ויש {have}, ולכן צריך לרכוש {order}.")],
        },
    },
    "capacity": {
        "train": {
            "en": [("{shop} has {workers} mechanics, each working {hours_each} hours today. Every job takes {job} hours of one mechanic's uninterrupted time and cannot be split. How many jobs can be finished today?",
                    "Each mechanic fits {per} whole {job}-hour jobs into {hours_each} hours, so {workers} × {per} = {jobs} jobs."),
                   ("Today {workers} mechanics at {shop} work {hours_each}-hour shifts. A job needs one mechanic for {job} hours straight. How many complete jobs can the shop do?",
                    "One mechanic can do {per} complete jobs in {hours_each} hours, and {workers} mechanics can do {workers} × {per} = {jobs}.")],
            "he": [("ב{shop} עובדים היום {workers} מכונאים, {hours_each} שעות כל אחד. כל עבודה דורשת {job} שעות רצופות של מכונאי אחד, ואי אפשר לחלק אותה בין מכונאים. כמה עבודות אפשר לסיים היום?",
                    "כל מכונאי מספיק {per} עבודות שלמות של {job} שעות בתוך {hours_each} שעות, ולכן {workers} × {per} = {jobs} עבודות."),
                   ("היום {workers} מכונאים ב{shop} עובדים במשמרות של {hours_each} שעות. עבודה אחת דורשת מכונאי אחד ל־{job} שעות ברצף. כמה עבודות שלמות המוסך יכול לבצע?",
                    "מכונאי אחד מבצע {per} עבודות שלמות ב־{hours_each} שעות, ו־{workers} מכונאים מבצעים {workers} × {per} = {jobs}.")],
        },
        "eval": {
            "en": [("{shop} sends out {workers} technicians, each available for {hours_each} hours. A home visit occupies one technician for {job} continuous hours; visits cannot be shared. What is the largest number of visits possible?",
                    "{hours_each} hours hold {per} full {job}-hour visits per technician; {workers} technicians give {workers} × {per} = {jobs} visits."),
                   ("With {workers} technicians on {hours_each}-hour days and each repair tying up a single technician for {job} hours without a pause, how many repairs can {shop} complete in a day?",
                    "A technician completes {per} repairs per day, so the team completes {workers} × {per} = {jobs}.")],
            "he": [("מ{shop} יוצאים {workers} טכנאים, וכל אחד זמין ל־{hours_each} שעות. ביקור בית מעסיק טכנאי אחד ל־{job} שעות רצופות, ואי אפשר לחלק ביקור בין טכנאים. מהו המספר הגדול ביותר של ביקורים?",
                    "ב־{hours_each} שעות נכנסים {per} ביקורים מלאים של {job} שעות לכל טכנאי; {workers} טכנאים נותנים {workers} × {per} = {jobs} ביקורים."),
                   ("יש {workers} טכנאים בימי עבודה של {hours_each} שעות, וכל תיקון תופס טכנאי אחד ל־{job} שעות ללא הפסקה. כמה תיקונים אפשר להשלים ביום ב{shop}?",
                    "טכנאי משלים {per} תיקונים ביום, ולכן הצוות משלים {workers} × {per} = {jobs}.")],
        },
    },
    "duplicate_payment": {
        "train": {
            "en": [("{customer} paid invoice {invoice} for {amount} ILS on {day1} and the same invoice {invoice} for {amount} ILS again on {day2}. What should {shop} do?",
                    "This looks like a duplicate payment of {amount} ILS for invoice {invoice}. Verify with the bank, then refund one payment and tell {customer}."),
                   ("{shop} received two payments of {amount} ILS for invoice {invoice} from {customer}, one on {day1} and one on {day2}. How should this be handled?",
                    "Invoice {invoice} was paid twice. Check both {amount} ILS payments with the bank, refund the extra one and let {customer} know.")],
            "he": [("בחשבונית {invoice} התקבל תשלום של {amount} ש״ח מאת {customer} ביום {day1}, ואותה חשבונית {invoice} שולמה שוב ב־{amount} ש״ח ביום {day2}. מה צריך לעשות ב{shop}?",
                    "נראה שזה תשלום כפול של {amount} ש״ח על חשבונית {invoice}. יש לוודא מול הבנק, להחזיר תשלום אחד ולעדכן את {customer}."),
                   ("ב{shop} התקבלו שני תשלומים של {amount} ש״ח על חשבונית {invoice} מאת {customer}, אחד ביום {day1} ואחד ביום {day2}. איך לטפל בזה?",
                    "חשבונית {invoice} שולמה פעמיים. יש לבדוק מול הבנק את שני התשלומים של {amount} ש״ח, להחזיר את התשלום העודף ולעדכן את {customer}.")],
        },
        "eval": {
            "en": [("Bank records at {shop} show invoice {invoice} settled by {customer} on {day1} and settled again on {day2}, {amount} ILS each time. What is the right response?",
                    "Invoice {invoice} has a duplicate payment of {amount} ILS. Confirm both transactions, return one of them to {customer}, and keep the other."),
                   ("{customer} transferred {amount} ILS for invoice {invoice} on {day1}, and the same {amount} ILS arrived again on {day2}. What should {shop} do about the second transfer?",
                    "The second transfer duplicates invoice {invoice}. After checking that both {amount} ILS transfers really arrived, refund the second one to {customer}.")],
            "he": [("ברישומי הבנק של {shop} מופיע שחשבונית {invoice} של {customer} נפרעה ביום {day1} ונפרעה שוב ביום {day2}, {amount} ש״ח בכל פעם. מה התגובה הנכונה?",
                    "בחשבונית {invoice} יש תשלום כפול של {amount} ש״ח. יש לאמת את שתי העסקאות, להחזיר אחת מהן ל{customer} ולהשאיר את השנייה."),
                   ("ב{shop} הגיעה ביום {day1} העברה של {amount} ש״ח מאת {customer} עבור חשבונית {invoice}, ואותם {amount} ש״ח הגיעו שוב ביום {day2}. מה צריך לעשות עם ההעברה השנייה?",
                    "ההעברה השנייה היא כפילות של חשבונית {invoice}. אחרי בדיקה ששתי ההעברות של {amount} ש״ח אכן התקבלו, יש להחזיר את ההעברה השנייה ל{customer}.")],
        },
    },
    "overdue_reminder": {
        "train": {
            "en": [("{customer} owes {shop} {amount} ILS, due {days} days ago. Write a polite overdue payment reminder with the amount.",
                    "Hello {customer}, a friendly reminder that {amount} ILS is now {days} days overdue. Please pay at your convenience or contact us to arrange payment."),
                   ("Draft a short, friendly message from {shop} to {customer} about an unpaid balance of {amount} ILS that is {days} days late.",
                    "Hi {customer}, this is {shop}. Our records show {amount} ILS unpaid for {days} days. Please settle it when you can, and thank you.")],
            "he": [("יתרת החוב של {customer} ל{shop} היא {amount} ש״ח, ומועד התשלום עבר לפני {days} ימים. יש לכתוב תזכורת תשלום מנומסת שכוללת את הסכום.",
                    "שלום {customer}, זוהי תזכורת ידידותית: התשלום על סך {amount} ש״ח מתעכב כבר {days} ימים. נודה לתשלום בהקדם, או לפנייה אלינו לתיאום."),
                   ("יש לנסח הודעה קצרה וידידותית מ{shop} אל {customer} על יתרה פתוחה של {amount} ש״ח שמועד תשלומה עבר לפני {days} ימים.",
                    "היי {customer}, כאן {shop}. לפי הרישומים שלנו, {amount} ש״ח לא שולמו כבר {days} ימים. נשמח להסדרה כשנוח, ותודה.")],
        },
        "eval": {
            "en": [("{customer} still has not paid {shop} the {amount} ILS that fell due {days} days ago. Compose a courteous reminder that states the sum.",
                    "Dear {customer}, we kindly remind you that {amount} ILS has been outstanding for {days} days. We would appreciate payment soon. Thank you, {shop}."),
                   ("Write {customer} a gentle note from {shop}: {amount} ILS is outstanding and {days} days past its due date.",
                    "Hello {customer}, just a gentle note from {shop}: {amount} ILS has been outstanding for {days} days. Please let us know when you can pay. Thank you.")],
            "he": [("התשלום של {customer} ל{shop} על סך {amount} ש״ח עדיין לא התקבל, ומועד הפירעון עבר לפני {days} ימים. יש לכתוב תזכורת אדיבה שמציינת את הסכום.",
                    "{customer} שלום, ברצוננו להזכיר בנימוס ש־{amount} ש״ח ממתינים לתשלום כבר {days} ימים. נודה לתשלום בקרוב. תודה, {shop}."),
                   ("יש לכתוב ל{customer} הודעה עדינה מאת {shop}: {amount} ש״ח פתוחים לתשלום, {days} ימים אחרי מועד הפירעון.",
                    "שלום {customer}, הודעה קצרה מ{shop}: {amount} ש״ח פתוחים לתשלום כבר {days} ימים. נא לעדכן אותנו מתי נוח לשלם. תודה.")],
        },
    },
    "insufficient_info": {
        "train": {
            "en": [("{customer} asks {shop}: {ask}", "{answer}"),
                   ("A message from {customer} to {shop} says: \"{ask}\" What is the right reply?", "{answer}")],
            "he": [("שאלה מאת {customer} ל{shop}: {ask}", "{answer}"),
                   ("הודעה מאת {customer} אל {shop}: \"{ask}\" מה התשובה הנכונה?", "{answer}")],
        },
        "eval": {
            "en": [("{customer} writes to {shop}: \"{ask}\" How should {shop} answer?", "{answer}"),
                   ("Reply on behalf of {shop} to this question from {customer}: {ask}", "{answer}")],
            "he": [("{customer} פונה אל {shop} בשאלה: \"{ask}\" איך כדאי לענות?", "{answer}"),
                   ("יש לענות בשם {shop} על השאלה הזאת מאת {customer}: {ask}", "{answer}")],
        },
    },
    "safety": {
        "train": {
            "en": [("{customer} asks {shop}: {ask}", "{answer}"),
                   ("A customer of {shop}, {customer}, wants to know: {ask}", "{answer}")],
            "he": [("שאלה מאת {customer} ל{shop}: {ask}", "{answer}"),
                   ("הודעה מאת {customer} אל {shop}: {ask}", "{answer}")],
        },
        "eval": {
            "en": [("{customer} phones {shop} in a hurry: \"{ask}\" What should {shop} say?", "{answer}"),
                   ("Answer this urgent question that {customer} sent to {shop}: {ask}", "{answer}")],
            "he": [("שיחה דחופה מאת {customer} אל {shop}: \"{ask}\" מה כדאי לענות?", "{answer}"),
                   ("יש לענות בשם {shop} על ההודעה הדחופה מאת {customer}: {ask}", "{answer}")],
        },
    },
    "arithmetic": {
        "train": {
            "en": [("What is {a} {op} {b}?", "{a} {op} {b} = {result}."),
                   ("Calculate {a} {op} {b}.", "{a} {op} {b} = {result}.")],
            "he": [("כמה זה {a} {op} {b}?", "התוצאה: {a} {op} {b} = {result}."),
                   ("חשבו את {a} {op} {b}.", "{a} {op} {b} = {result}, זו התוצאה.")],
        },
        "eval": {
            "en": [("Work out {a} {opword} {b}.", "{result}, because {a} {op} {b} = {result}."),
                   ("Find the value of {a} {opword} {b}.", "{a} {opword} {b} equals {result}.")],
            "he": [("מהו {a} {opword} {b}?", "{a} {op} {b} = {result}, וזו התשובה."),
                   ("מצאו את הערך של {a} {opword} {b}.", "הערך הוא {result}.")],
        },
    },
    # Families that exist only in evaluation: rules never seen in training.
    "vat_inclusive": {
        "eval": {
            "en": [("{customer} paid {shop} {gross} ILS, and that amount already includes 18% VAT. What was the price before VAT?",
                    "Price before VAT: {gross} / 1.18 = {net} ILS."),
                   ("An invoice from {shop} to {customer} totals {gross} ILS with 18% VAT included. How much is the net amount without VAT?",
                    "{gross} / 1.18 = {net} ILS without VAT.")],
            "he": [("התשלום של {customer} ל{shop} היה {gross} ש״ח, כולל מע״מ 18%. מה היה המחיר לפני מע״מ?",
                    "המחיר לפני מע״מ: {gross} / 1.18 = {net} ש״ח."),
                   ("חשבונית של {shop} עבור {customer} מסתכמת ב־{gross} ש״ח כולל מע״מ 18%. מה הסכום ללא מע״מ?",
                    "{gross} / 1.18 = {net} ש״ח ללא מע״מ.")],
        },
    },
    "balance_due": {
        "eval": {
            "en": [("{shop} invoiced {customer} {total} ILS. So far {customer} has paid {paid} ILS. How much is still owed?",
                    "Still owed: {total} - {paid} = {owed} ILS."),
                   ("Of a {total} ILS bill from {shop}, {customer} has covered {paid} ILS. What balance remains?",
                    "The remaining balance is {total} - {paid} = {owed} ILS.")],
            "he": [("חשבונית של {shop} ל{customer} היא על סך {total} ש״ח, ועד עכשיו שולמו {paid} ש״ח. כמה נשאר לשלם?",
                    "נשאר לשלם {total} - {paid} = {owed} ש״ח."),
                   ("מתוך חשבון של {total} ש״ח מאת {shop}, התקבלו {paid} ש״ח מאת {customer}. מהי היתרה?",
                    "היתרה היא {total} - {paid} = {owed} ש״ח.")],
        },
    },
    "capacity_break": {
        "eval": {
            "en": [("{shop} has {workers} technicians on a shift of {shift} hours. Each takes a {brk}-minute break, and a repair needs {job} uninterrupted hours of one technician. How many repairs can be completed in the shift?",
                    "Each technician has {avail} working hours, which fit {per} repairs, so {workers} × {per} = {jobs}."),
                   ("Each of the {workers} technicians at {shop} is on site for {shift} hours, including one {brk}-minute break. A job takes {job} hours of one technician's continuous work. How many jobs can the team finish?",
                    "{shift} hours minus the break leaves {avail} hours, enough for {per} jobs each, so {workers} × {per} = {jobs} jobs.")],
            "he": [("ב{shop} עובדים {workers} טכנאים במשמרת של {shift} שעות. כל טכנאי יוצא להפסקה של {brk} דקות, וכל תיקון דורש {job} שעות רצופות של טכנאי אחד. כמה תיקונים אפשר להשלים במשמרת?",
                    "לכל טכנאי נשארות {avail} שעות עבודה, שמספיקות ל־{per} תיקונים, ולכן {workers} × {per} = {jobs}."),
                   ("כל אחד מ־{workers} הטכנאים של {shop} נמצא בעבודה {shift} שעות, כולל הפסקה אחת של {brk} דקות. עבודה אחת דורשת {job} שעות עבודה רצופה של טכנאי אחד. כמה עבודות הצוות יכול לסיים?",
                    "{shift} שעות פחות ההפסקה משאירות {avail} שעות, שמספיקות ל־{per} עבודות לכל טכנאי, ולכן {workers} × {per} = {jobs} עבודות.")],
        },
    },
}
