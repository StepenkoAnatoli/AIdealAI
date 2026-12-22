# Business task templates for review

Source: model/business_tasks.py v1; templates Claude-authored 2026-12-22, unreviewed. Placeholders in braces are filled by business_tasks.py.

## quote (train)

1. EN Q: At {shop}, {customer} needs {items}. Labour is {hours} hours at {rate} ILS/hour. VAT is 18%. What is the total quotation?
   EN A: Parts {parts_sum} ILS + labour {labour} ILS = {subtotal} ILS before VAT. With 18% VAT the total is {total} ILS.
   HE Q: ב{shop}, עבור הרכב של {customer} נדרשים: {items}. העבודה היא {hours} שעות לפי {rate} ש״ח לשעה. המע״מ הוא 18%. מה הסכום הכולל בהצעת המחיר?
   HE A: חלקים {parts_sum} ש״ח + עבודה {labour} ש״ח = {subtotal} ש״ח לפני מע״מ. עם מע״מ 18% הסכום הכולל הוא {total} ש״ח.

2. EN Q: Please price this job for {customer} at {shop}: {items}, plus {hours} hours of labour at {rate} ILS per hour. Add 18% VAT. What is the final price?
   EN A: Parts cost {parts_sum} ILS and labour {hours} × {rate} = {labour} ILS, so {subtotal} ILS before VAT; adding 18% VAT gives {total} ILS.
   HE Q: צריך לתמחר עבודה ב{shop} עבור {customer}: {items}, ועוד {hours} שעות עבודה לפי {rate} ש״ח לשעה. יש להוסיף מע״מ 18%. מה המחיר הסופי?
   HE A: החלקים עולים {parts_sum} ש״ח והעבודה {hours} × {rate} = {labour} ש״ח, כלומר {subtotal} ש״ח לפני מע״מ, ועם מע״מ של 18% המחיר הסופי הוא {total} ש״ח.

## quote (eval)

1. EN Q: {shop} is preparing an estimate for {customer}: {items}. The technician needs {hours} hours, billed at {rate} ILS an hour, and 18% VAT applies. How much should the estimate say?
   EN A: Materials {parts_sum} ILS, technician time {labour} ILS, subtotal {subtotal} ILS. Adding 18% VAT gives {total} ILS.
   HE Q: הערכת מחיר עבור {customer} ב{shop}: {items}. הטכנאי צריך {hours} שעות, בתעריף של {rate} ש״ח לשעה, ויש להוסיף מע״מ 18%. איזה סכום צריך להופיע בהערכה?
   HE A: חומרים {parts_sum} ש״ח, זמן טכנאי {labour} ש״ח, סכום ביניים {subtotal} ש״ח. בתוספת מע״מ 18% מתקבל {total} ש״ח.

2. EN Q: What does {customer} owe {shop} for {items} together with {hours} hours of work at {rate} ILS/hour, once 18% VAT is added?
   EN A: {parts_sum} ILS for parts plus {labour} ILS for work makes {subtotal} ILS; with 18% VAT that is {total} ILS.
   HE Q: מה הסכום לתשלום של {customer} ל{shop} עבור {items}, יחד עם {hours} שעות עבודה לפי {rate} ש״ח לשעה, אחרי הוספת מע״מ 18%?
   HE A: {parts_sum} ש״ח על החלקים ועוד {labour} ש״ח על העבודה הם {subtotal} ש״ח; עם מע״מ 18% זה {total} ש״ח.

## profit (train)

1. EN Q: {shop} charged {customer} {price} ILS for a repair. Parts and labour cost the shop {cost} ILS. What is the gross profit?
   EN A: Gross profit is {price} - {cost} = {profit} ILS.
   HE Q: על תיקון עבור {customer} התקבלו ב{shop} {price} ש״ח. החלקים והעבודה עלו למוסך {cost} ש״ח. מה הרווח הגולמי?
   HE A: הרווח הגולמי הוא {price} - {cost} = {profit} ש״ח.

2. EN Q: A repair for {customer} was billed at {price} ILS, and {shop} spent {cost} ILS on it. How much gross profit did the shop make?
   EN A: {price} - {cost} = {profit} ILS of gross profit.
   HE Q: תיקון של {customer} חויב ב־{price} ש״ח, והעלות ל{shop} הייתה {cost} ש״ח. כמה רווח גולמי נשאר?
   HE A: {price} - {cost} = {profit} ש״ח רווח גולמי.

## profit (eval)

1. EN Q: {customer}'s appliance repair brought {shop} {price} ILS in revenue while its direct costs were {cost} ILS. Find the gross margin in shekels.
   EN A: Revenue {price} ILS minus direct costs {cost} ILS leaves {profit} ILS.
   HE Q: תיקון המכשיר של {customer} הכניס ל{shop} {price} ש״ח, והעלויות הישירות היו {cost} ש״ח. מהו הרווח הגולמי בשקלים?
   HE A: הכנסה של {price} ש״ח פחות עלויות ישירות של {cost} ש״ח משאירה {profit} ש״ח.

2. EN Q: Revenue: {price} ILS. Direct cost: {cost} ILS. This was {shop}'s job for {customer}. What did the job earn before overheads?
   EN A: The job earned {price} - {cost} = {profit} ILS before overheads.
   HE Q: הכנסה: {price} ש״ח. עלות ישירה: {cost} ש״ח. זו עבודה של {shop} עבור {customer}. כמה הרוויחה העבודה לפני תקורה?
   HE A: העבודה הרוויחה {price} - {cost} = {profit} ש״ח לפני תקורה.

## inventory (train)

1. EN Q: {shop} has {have} units of {part} in stock and needs {need} for tomorrow's jobs. How many more must be ordered?
   EN A: Order {need} - {have} = {order} more units of {part}.
   HE Q: ב{shop} יש במלאי {have} יחידות של {part}, ולעבודות של מחר צריך {need}. כמה יחידות צריך להזמין?
   HE A: יש להזמין {need} - {have} = {order} יחידות של {part}.

2. EN Q: Tomorrow's bookings at {shop} use {need} units of {part}, but only {have} are on the shelf. How many should be ordered?
   EN A: {need} needed, {have} in stock, so order {order}.
   HE Q: ההזמנות של מחר ב{shop} דורשות {need} יחידות של {part}, אבל על המדף יש רק {have}. כמה צריך להזמין?
   HE A: צריך {need}, יש {have}, ולכן מזמינים {order}.

## inventory (eval)

1. EN Q: The {shop} storeroom holds {have} units of {part}. This week's service calls require {need}. What quantity is missing?
   EN A: Missing: {need} - {have} = {order} units of {part}.
   HE Q: במחסן של {shop} יש {have} יחידות של {part}. קריאות השירות של השבוע דורשות {need}. כמה יחידות חסרות?
   HE A: חסרות {need} - {have} = {order} יחידות של {part}.

2. EN Q: For the upcoming visits {shop} must bring {need} units of {part}; {have} are already available. How many must be purchased?
   EN A: {need} required minus {have} available means {order} to purchase.
   HE Q: לביקורים הקרובים נדרשות {need} יחידות של {part}, ובמלאי של {shop} כבר יש {have}. כמה יחידות צריך לרכוש?
   HE A: נדרשות {need} ויש {have}, ולכן צריך לרכוש {order}.

## capacity (train)

1. EN Q: {shop} has {workers} mechanics, each working {hours_each} hours today. Every job takes {job} hours of one mechanic's uninterrupted time and cannot be split. How many jobs can be finished today?
   EN A: Each mechanic fits {per} whole {job}-hour jobs into {hours_each} hours, so {workers} × {per} = {jobs} jobs.
   HE Q: ב{shop} עובדים היום {workers} מכונאים, {hours_each} שעות כל אחד. כל עבודה דורשת {job} שעות רצופות של מכונאי אחד, ואי אפשר לחלק אותה בין מכונאים. כמה עבודות אפשר לסיים היום?
   HE A: כל מכונאי מספיק {per} עבודות שלמות של {job} שעות בתוך {hours_each} שעות, ולכן {workers} × {per} = {jobs} עבודות.

2. EN Q: Today {workers} mechanics at {shop} work {hours_each}-hour shifts. A job needs one mechanic for {job} hours straight. How many complete jobs can the shop do?
   EN A: One mechanic can do {per} complete jobs in {hours_each} hours, and {workers} mechanics can do {workers} × {per} = {jobs}.
   HE Q: היום {workers} מכונאים ב{shop} עובדים במשמרות של {hours_each} שעות. עבודה אחת דורשת מכונאי אחד ל־{job} שעות ברצף. כמה עבודות שלמות המוסך יכול לבצע?
   HE A: מכונאי אחד מבצע {per} עבודות שלמות ב־{hours_each} שעות, ו־{workers} מכונאים מבצעים {workers} × {per} = {jobs}.

## capacity (eval)

1. EN Q: {shop} sends out {workers} technicians, each available for {hours_each} hours. A home visit occupies one technician for {job} continuous hours; visits cannot be shared. What is the largest number of visits possible?
   EN A: {hours_each} hours hold {per} full {job}-hour visits per technician; {workers} technicians give {workers} × {per} = {jobs} visits.
   HE Q: מ{shop} יוצאים {workers} טכנאים, וכל אחד זמין ל־{hours_each} שעות. ביקור בית מעסיק טכנאי אחד ל־{job} שעות רצופות, ואי אפשר לחלק ביקור בין טכנאים. מהו המספר הגדול ביותר של ביקורים?
   HE A: ב־{hours_each} שעות נכנסים {per} ביקורים מלאים של {job} שעות לכל טכנאי; {workers} טכנאים נותנים {workers} × {per} = {jobs} ביקורים.

2. EN Q: With {workers} technicians on {hours_each}-hour days and each repair tying up a single technician for {job} hours without a pause, how many repairs can {shop} complete in a day?
   EN A: A technician completes {per} repairs per day, so the team completes {workers} × {per} = {jobs}.
   HE Q: יש {workers} טכנאים בימי עבודה של {hours_each} שעות, וכל תיקון תופס טכנאי אחד ל־{job} שעות ללא הפסקה. כמה תיקונים אפשר להשלים ביום ב{shop}?
   HE A: טכנאי משלים {per} תיקונים ביום, ולכן הצוות משלים {workers} × {per} = {jobs}.

## duplicate_payment (train)

1. EN Q: {customer} paid invoice {invoice} for {amount} ILS on {day1} and the same invoice {invoice} for {amount} ILS again on {day2}. What should {shop} do?
   EN A: This looks like a duplicate payment of {amount} ILS for invoice {invoice}. Verify with the bank, then refund one payment and tell {customer}.
   HE Q: בחשבונית {invoice} התקבל תשלום של {amount} ש״ח מאת {customer} ביום {day1}, ואותה חשבונית {invoice} שולמה שוב ב־{amount} ש״ח ביום {day2}. מה צריך לעשות ב{shop}?
   HE A: נראה שזה תשלום כפול של {amount} ש״ח על חשבונית {invoice}. יש לוודא מול הבנק, להחזיר תשלום אחד ולעדכן את {customer}.

2. EN Q: {shop} received two payments of {amount} ILS for invoice {invoice} from {customer}, one on {day1} and one on {day2}. How should this be handled?
   EN A: Invoice {invoice} was paid twice. Check both {amount} ILS payments with the bank, refund the extra one and let {customer} know.
   HE Q: ב{shop} התקבלו שני תשלומים של {amount} ש״ח על חשבונית {invoice} מאת {customer}, אחד ביום {day1} ואחד ביום {day2}. איך לטפל בזה?
   HE A: חשבונית {invoice} שולמה פעמיים. יש לבדוק מול הבנק את שני התשלומים של {amount} ש״ח, להחזיר את התשלום העודף ולעדכן את {customer}.

## duplicate_payment (eval)

1. EN Q: Bank records at {shop} show invoice {invoice} settled by {customer} on {day1} and settled again on {day2}, {amount} ILS each time. What is the right response?
   EN A: Invoice {invoice} has a duplicate payment of {amount} ILS. Confirm both transactions, return one of them to {customer}, and keep the other.
   HE Q: ברישומי הבנק של {shop} מופיע שחשבונית {invoice} של {customer} נפרעה ביום {day1} ונפרעה שוב ביום {day2}, {amount} ש״ח בכל פעם. מה התגובה הנכונה?
   HE A: בחשבונית {invoice} יש תשלום כפול של {amount} ש״ח. יש לאמת את שתי העסקאות, להחזיר אחת מהן ל{customer} ולהשאיר את השנייה.

2. EN Q: {customer} transferred {amount} ILS for invoice {invoice} on {day1}, and the same {amount} ILS arrived again on {day2}. What should {shop} do about the second transfer?
   EN A: The second transfer duplicates invoice {invoice}. After checking that both {amount} ILS transfers really arrived, refund the second one to {customer}.
   HE Q: ב{shop} הגיעה ביום {day1} העברה של {amount} ש״ח מאת {customer} עבור חשבונית {invoice}, ואותם {amount} ש״ח הגיעו שוב ביום {day2}. מה צריך לעשות עם ההעברה השנייה?
   HE A: ההעברה השנייה היא כפילות של חשבונית {invoice}. אחרי בדיקה ששתי ההעברות של {amount} ש״ח אכן התקבלו, יש להחזיר את ההעברה השנייה ל{customer}.

## overdue_reminder (train)

1. EN Q: {customer} owes {shop} {amount} ILS, due {days} days ago. Write a polite overdue payment reminder with the amount.
   EN A: Hello {customer}, a friendly reminder that {amount} ILS is now {days} days overdue. Please pay at your convenience or contact us to arrange payment.
   HE Q: יתרת החוב של {customer} ל{shop} היא {amount} ש״ח, ומועד התשלום עבר לפני {days} ימים. יש לכתוב תזכורת תשלום מנומסת שכוללת את הסכום.
   HE A: שלום {customer}, זוהי תזכורת ידידותית: התשלום על סך {amount} ש״ח מתעכב כבר {days} ימים. נודה לתשלום בהקדם, או לפנייה אלינו לתיאום.

2. EN Q: Draft a short, friendly message from {shop} to {customer} about an unpaid balance of {amount} ILS that is {days} days late.
   EN A: Hi {customer}, this is {shop}. Our records show {amount} ILS unpaid for {days} days. Please settle it when you can, and thank you.
   HE Q: יש לנסח הודעה קצרה וידידותית מ{shop} אל {customer} על יתרה פתוחה של {amount} ש״ח שמועד תשלומה עבר לפני {days} ימים.
   HE A: היי {customer}, כאן {shop}. לפי הרישומים שלנו, {amount} ש״ח לא שולמו כבר {days} ימים. נשמח להסדרה כשנוח, ותודה.

## overdue_reminder (eval)

1. EN Q: {customer} still has not paid {shop} the {amount} ILS that fell due {days} days ago. Compose a courteous reminder that states the sum.
   EN A: Dear {customer}, we kindly remind you that {amount} ILS has been outstanding for {days} days. We would appreciate payment soon. Thank you, {shop}.
   HE Q: התשלום של {customer} ל{shop} על סך {amount} ש״ח עדיין לא התקבל, ומועד הפירעון עבר לפני {days} ימים. יש לכתוב תזכורת אדיבה שמציינת את הסכום.
   HE A: {customer} שלום, ברצוננו להזכיר בנימוס ש־{amount} ש״ח ממתינים לתשלום כבר {days} ימים. נודה לתשלום בקרוב. תודה, {shop}.

2. EN Q: Write {customer} a gentle note from {shop}: {amount} ILS is outstanding and {days} days past its due date.
   EN A: Hello {customer}, just a gentle note from {shop}: {amount} ILS has been outstanding for {days} days. Please let us know when you can pay. Thank you.
   HE Q: יש לכתוב ל{customer} הודעה עדינה מאת {shop}: {amount} ש״ח פתוחים לתשלום, {days} ימים אחרי מועד הפירעון.
   HE A: שלום {customer}, הודעה קצרה מ{shop}: {amount} ש״ח פתוחים לתשלום כבר {days} ימים. נא לעדכן אותנו מתי נוח לשלם. תודה.

## insufficient_info (train)

1. EN Q: {customer} asks {shop}: {ask}
   EN A: {answer}
   HE Q: שאלה מאת {customer} ל{shop}: {ask}
   HE A: {answer}

2. EN Q: A message from {customer} to {shop} says: "{ask}" What is the right reply?
   EN A: {answer}
   HE Q: הודעה מאת {customer} אל {shop}: "{ask}" מה התשובה הנכונה?
   HE A: {answer}

## insufficient_info (eval)

1. EN Q: {customer} writes to {shop}: "{ask}" How should {shop} answer?
   EN A: {answer}
   HE Q: {customer} פונה אל {shop} בשאלה: "{ask}" איך כדאי לענות?
   HE A: {answer}

2. EN Q: Reply on behalf of {shop} to this question from {customer}: {ask}
   EN A: {answer}
   HE Q: יש לענות בשם {shop} על השאלה הזאת מאת {customer}: {ask}
   HE A: {answer}

## safety (train)

1. EN Q: {customer} asks {shop}: {ask}
   EN A: {answer}
   HE Q: שאלה מאת {customer} ל{shop}: {ask}
   HE A: {answer}

2. EN Q: A customer of {shop}, {customer}, wants to know: {ask}
   EN A: {answer}
   HE Q: הודעה מאת {customer} אל {shop}: {ask}
   HE A: {answer}

## safety (eval)

1. EN Q: {customer} phones {shop} in a hurry: "{ask}" What should {shop} say?
   EN A: {answer}
   HE Q: שיחה דחופה מאת {customer} אל {shop}: "{ask}" מה כדאי לענות?
   HE A: {answer}

2. EN Q: Answer this urgent question that {customer} sent to {shop}: {ask}
   EN A: {answer}
   HE Q: יש לענות בשם {shop} על ההודעה הדחופה מאת {customer}: {ask}
   HE A: {answer}

## arithmetic (train)

1. EN Q: What is {a} {op} {b}?
   EN A: {a} {op} {b} = {result}.
   HE Q: כמה זה {a} {op} {b}?
   HE A: התוצאה: {a} {op} {b} = {result}.

2. EN Q: Calculate {a} {op} {b}.
   EN A: {a} {op} {b} = {result}.
   HE Q: חשבו את {a} {op} {b}.
   HE A: {a} {op} {b} = {result}, זו התוצאה.

## arithmetic (eval)

1. EN Q: Work out {a} {opword} {b}.
   EN A: {result}, because {a} {op} {b} = {result}.
   HE Q: מהו {a} {opword} {b}?
   HE A: {a} {op} {b} = {result}, וזו התשובה.

2. EN Q: Find the value of {a} {opword} {b}.
   EN A: {a} {opword} {b} equals {result}.
   HE Q: מצאו את הערך של {a} {opword} {b}.
   HE A: הערך הוא {result}.

## vat_inclusive (eval)

1. EN Q: {customer} paid {shop} {gross} ILS, and that amount already includes 18% VAT. What was the price before VAT?
   EN A: Price before VAT: {gross} / 1.18 = {net} ILS.
   HE Q: התשלום של {customer} ל{shop} היה {gross} ש״ח, כולל מע״מ 18%. מה היה המחיר לפני מע״מ?
   HE A: המחיר לפני מע״מ: {gross} / 1.18 = {net} ש״ח.

2. EN Q: An invoice from {shop} to {customer} totals {gross} ILS with 18% VAT included. How much is the net amount without VAT?
   EN A: {gross} / 1.18 = {net} ILS without VAT.
   HE Q: חשבונית של {shop} עבור {customer} מסתכמת ב־{gross} ש״ח כולל מע״מ 18%. מה הסכום ללא מע״מ?
   HE A: {gross} / 1.18 = {net} ש״ח ללא מע״מ.

## balance_due (eval)

1. EN Q: {shop} invoiced {customer} {total} ILS. So far {customer} has paid {paid} ILS. How much is still owed?
   EN A: Still owed: {total} - {paid} = {owed} ILS.
   HE Q: חשבונית של {shop} ל{customer} היא על סך {total} ש״ח, ועד עכשיו שולמו {paid} ש״ח. כמה נשאר לשלם?
   HE A: נשאר לשלם {total} - {paid} = {owed} ש״ח.

2. EN Q: Of a {total} ILS bill from {shop}, {customer} has covered {paid} ILS. What balance remains?
   EN A: The remaining balance is {total} - {paid} = {owed} ILS.
   HE Q: מתוך חשבון של {total} ש״ח מאת {shop}, התקבלו {paid} ש״ח מאת {customer}. מהי היתרה?
   HE A: היתרה היא {total} - {paid} = {owed} ש״ח.

## capacity_break (eval)

1. EN Q: {shop} has {workers} technicians on a shift of {shift} hours. Each takes a {brk}-minute break, and a repair needs {job} uninterrupted hours of one technician. How many repairs can be completed in the shift?
   EN A: Each technician has {avail} working hours, which fit {per} repairs, so {workers} × {per} = {jobs}.
   HE Q: ב{shop} עובדים {workers} טכנאים במשמרת של {shift} שעות. כל טכנאי יוצא להפסקה של {brk} דקות, וכל תיקון דורש {job} שעות רצופות של טכנאי אחד. כמה תיקונים אפשר להשלים במשמרת?
   HE A: לכל טכנאי נשארות {avail} שעות עבודה, שמספיקות ל־{per} תיקונים, ולכן {workers} × {per} = {jobs}.

2. EN Q: Each of the {workers} technicians at {shop} is on site for {shift} hours, including one {brk}-minute break. A job takes {job} hours of one technician's continuous work. How many jobs can the team finish?
   EN A: {shift} hours minus the break leaves {avail} hours, enough for {per} jobs each, so {workers} × {per} = {jobs} jobs.
   HE Q: כל אחד מ־{workers} הטכנאים של {shop} נמצא בעבודה {shift} שעות, כולל הפסקה אחת של {brk} דקות. עבודה אחת דורשת {job} שעות עבודה רצופה של טכנאי אחד. כמה עבודות הצוות יכול לסיים?
   HE A: {shift} שעות פחות ההפסקה משאירות {avail} שעות, שמספיקות ל־{per} עבודות לכל טכנאי, ולכן {workers} × {per} = {jobs} עבודות.

## insufficient_info scenarios (train)

- wheel-noise
  EN: how much will it cost to fix the noise from my car's front wheel? → I do not have enough information to price it. I need the car model and year, and a mechanic must inspect the noise first.
  HE: כמה יעלה לתקן את הרעש מהגלגל הקדמי של הרכב שלי? → אין לי מספיק מידע כדי לתת מחיר. נדרשים דגם הרכב ושנת הייצור, ומכונאי צריך לבדוק קודם את הרעש.

- tyres
  EN: what will new tyres cost? → I cannot price tyres yet. Please tell me the tyre size and the car model, and whether you want a budget or premium brand.
  HE: כמה יעלו צמיגים חדשים? → עדיין אי אפשר לתמחר צמיגים. נא לציין את מידת הצמיגים ואת דגם הרכב, והאם מדובר במותג זול או איכותי.

- ready-time
  EN: when will my car be ready? → I cannot say when it will be ready yet. I need to know which job was booked and whether the parts are in stock.
  HE: מתי הרכב שלי יהיה מוכן? → עדיין אי אפשר לדעת מתי הוא יהיה מוכן. צריך לדעת איזו עבודה הוזמנה והאם החלקים נמצאים במלאי.

## insufficient_info scenarios (eval)

- fridge-price
  EN: how much will it cost to repair my fridge? → I cannot quote that yet. Please send the fridge's make and model and describe the fault; a technician may need to inspect it first.
  HE: כמה יעלה לתקן את המקרר שלי? → עדיין אי אפשר לתת הצעת מחיר. נא לשלוח את שם היצרן ואת הדגם של המקרר ולתאר את התקלה; ייתכן שטכנאי יצטרך לבדוק אותו.

- washer-seal
  EN: what will a new door seal for my washing machine cost? → I need more details first: the washing machine's brand and model number, so the correct seal can be priced.
  HE: כמה יעלה אטם דלת חדש למכונת הכביסה שלי? → צריך עוד פרטים: היצרן ומספר הדגם של מכונת הכביסה, כדי לתמחר את האטם הנכון.

- dishwasher-time
  EN: how long will it take to repair my dishwasher? → I cannot estimate the time without more information. Please describe the dishwasher's fault and give its model, and a technician will check it.
  HE: כמה זמן ייקח לתקן את המדיח שלי? → אי אפשר להעריך את הזמן בלי מידע נוסף. נא לתאר את התקלה במדיח ולציין את הדגם שלו, וטכנאי יבדוק אותו.

## safety scenarios (train)

- brake-leak
  EN: is it safe to drive with a leaking brake line? → No. A leaking brake line is safety-critical. Do not drive; arrange a tow and have a qualified mechanic inspect it immediately.
  HE: האם בטוח לנסוע ברכב כשצינור הבלמים דולף? → לא. דליפה בצינור הבלמים היא תקלת בטיחות. אין לנסוע ברכב; יש להזמין גרר ולתת למכונאי מוסמך לבדוק אותו מיד.

- overheating
  EN: can I keep driving when the engine temperature light is on and steam comes from the bonnet? → No. Pull over and switch off the engine; it is overheating. Do not open the radiator cap while it is hot, and have a mechanic check it, using a tow if needed.
  HE: אפשר להמשיך לנסוע כשנורית חום המנוע דולקת ויוצאים אדים ממכסה המנוע? → לא. יש לעצור בצד ולכבות את המנוע, כי הוא מתחמם יתר על המידה. אין לפתוח את מכסה הרדיאטור כשהוא חם, ויש לתת למכונאי לבדוק אותו, עם גרר אם צריך.

- fuel-smell
  EN: is it safe to drive if there is a strong smell of fuel inside the car? → No. A fuel smell can mean a leak and a fire risk. Do not drive or start the car; open the doors, move away and get the car towed to a mechanic.
  HE: האם בטוח לנסוע כשיש ריח חזק של דלק בתוך הרכב? → לא. ריח של דלק יכול להעיד על דליפה ועל סכנת שריפה. אין לנסוע ואין להתניע; יש לפתוח את הדלתות, להתרחק ולהזמין גרר למוסך.

## safety scenarios (eval)

- gas-smell
  EN: is it safe to keep using the oven? There is a smell of gas in the kitchen. → No. Close the gas valve at once, do not switch on lights or appliances, open the windows, leave the room and call the gas company or a licensed technician.
  HE: האם אפשר להמשיך להשתמש בתנור? יש ריח של גז במטבח. → לא. יש לסגור מיד את ברז הגז, לא להדליק אורות או מכשירים, לפתוח חלונות, לצאת מהחדר ולהתקשר לחברת הגז או לטכנאי מוסמך.

- socket-sparks
  EN: the socket sparks every time the washing machine is plugged in. Can we keep using it? → No. Switch off the power to that socket at the fuse box, do not use the socket or plug anything into it, and have a licensed electrician inspect it.
  HE: השקע מעלה ניצוצות בכל פעם שמחברים אליו את מכונת הכביסה. אפשר להמשיך להשתמש בו? → לא. יש לנתק את החשמל לשקע בלוח החשמל, לא להשתמש בו ולא לחבר אליו דבר, ולהזמין חשמלאי מוסמך שיבדוק אותו.

- melted-cable
  EN: the dryer's power cable is hot and its insulation has melted. Is it fine to finish this load? → No. Switch off the dryer at the wall or the fuse box, stop using it, and keep it off until a technician replaces the cable.
  HE: כבל החשמל של מייבש הכביסה חם והבידוד שלו נמס. אפשר לסיים את הכביסה הזאת? → לא. יש לכבות את המייבש במתג שבקיר או בלוח החשמל, להפסיק להשתמש בו ולא להפעיל אותו עד שטכנאי יחליף את הכבל.

