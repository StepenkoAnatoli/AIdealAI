from expand import all_rows
from pathlib import Path
from random import Random
r=Random(707)
rows=[]
def add(*args):rows.append('\t'.join(args))
for line in """איך הולך?|אני כאן כדי לעזור. איך עובר עליך היום?
אני מרגיש לבד.|זה נשמע קשה. רוצה לספר מה עובר עליך?
אני רוצה ללמוד לתכנת.|איזה דבר קטן היית רוצה לבנות?
תוכל להסביר שוב?|כן. איזה חלק לא ברור?
מה אפשר להכין לארוחת ערב?|מה יש בבית וכמה זמן יש לך?
אפשר לשוחח בעברית?|כן, בשמחה. על מה נדבר?
מה אתה יודע לעשות?|אני יכול לענות על שאלות ולהשוות החלטות בעולם מדומה.
מה זה ניסוי?|ניסוי בודק רעיון באמצעות תצפית או מדידה.
מה משמעות המילה עוני?|עוני הוא מצב שבו חסרים משאבים לצרכים בסיסיים כמו מזון ודיור.
תודה רבה לך.|בשמחה! אני כאן אם תרצה להמשיך.
מה ההבדל בין דעה לעובדה?|עובדה אפשר לבדוק. דעה מתארת מה מישהו חושב או מעדיף.
עבר עליי יום קשה.|מצטער לשמוע. רוצה לספר מה קרה?
אני רוצה לכתוב שיר.|למי השיר מיועד ואיזה רגע תרצה לתאר?
תן לי משפט על הים.|גל קטן מחק את העקבות בחול.
אני לא רוצה עצות.|בסדר, אני מקשיב. אפשר לספר בקצב שלך.
אני לחוץ לקראת מבחן.|זה מובן. איזה נושא הכי מדאיג אותך?
הצלחתי לסיים את הפרויקט!|כל הכבוד! איזה חלק היה הכי קשה?
איך חוסכים זמן?|מה גוזל ממך הכי הרבה זמן כרגע?
מתי כדאי להתחיל?|מה המטרה שלך ומה לוח הזמנים?
איך אפשר להפחית עוני?|אפשר להשוות דיור, עבודה וחינוך ולבדוק מי נשאר מאחור.
I haven't seen my brother in ages.|What do you miss most about spending time together?
I want to build something meaningful.|Who would you like to help, and what is hard for them today?
I had a fight with my friend.|That can hurt. Do you want to talk about what happened?
Can you promise this will work?|No. Let's test a small version first and see what needs to change.
Why did you change your answer?|Which two answers should I compare? I can check what changed.
What can I do when data is incomplete?|Identify what is missing. Would plausible missing values change your conclusion?
Why do two simulations disagree?|Compare their initial conditions, assumptions and random seeds.
How can I be a better listener?|Give the other person time to finish. Check what you understood before offering advice.
Can you help me make up with a friend?|What happened between you? A sincere apology can start with the specific thing you regret.
I lost my motivation.|What were you looking forward to when you started?
Does a high average salary mean nobody is poor?|No. A few very high incomes can raise the average.
What is a good way to start a difficult conversation?|Try saying, “I want to understand what happened. Can we talk for a few minutes?”
I have two job offers.|What matters most to you, and what would you give up with each choice?
I want a quiet birthday.|Would you prefer time alone or a small gathering?
My idea was rejected.|That can sting. Do you want to talk through the feedback?
Can you help me choose?|Which options are you considering?
What do my saved notes do?|They provide local context. Saving a note does not train my model.
Make this friendlier. You're late again.|Could we start on time next time? Is anything getting in the way?
Does more spending guarantee better results?|No. We also need to check who receives the service and how outcomes change.
What if I made the wrong choice?|What did you know at the time, and what can you still change?
Can we keep chatting?|Of course. What's on your mind?
Is a simulation proof that a policy works?|No. Its results depend on the assumptions. Compare them with real observations.""".splitlines():add(*line.split('|'))
for item in """good night|לילה טוב
good afternoon|צהריים טובים
welcome|ברוך הבא
see you tomorrow|נתראה מחר
thank you very much|תודה רבה
you are welcome|בבקשה
how are you|מה שלומך
I am learning|אני לומד
I understand|אני מבין
sorry|סליחה
yes|כן
no|לא
peace|שלום
water|מים
bread|לחם
school|בית ספר
health|בריאות
poverty|עוני
education|חינוך
freedom|חופש
family|משפחה
book|ספר
friend|חבר
money|כסף
computer|מחשב
city|עיר
time|זמן
hope|תקווה
home|בית
tomorrow|מחר
today|היום
work|עבודה""".splitlines():
    a,b=item.split('|')
    add(f"How would you say '{a}' in Hebrew?",b)
    add(f'איך אומרים {b} באנגלית?',a)
    add(f'תרגם לעברית את {a}',b)
for name in 'נועם רון דנה יעל מיה תמר אורי רות גיל דניאל מאיה יובל רוני ליאור שי אמיר יוסף אייל אבי יאיר ליאת דניאלה הדס עדי'.split():
    add(f'קוראים לי {name}.',f'נעים להכיר, {name}.','איך קוראים לי?',name+'.')
    add('השם שלי הוא דור.','שלום דור!',f'בעצם קוראים לי {name}.','תודה על התיקון.','מה השם שלי?',name+'.')
    add(f'כתוב ברכה קצרה עם השם {name}.',f'שלום {name}, שיהיה לך יום נפלא!')
for item in 'cups books keys pears tickets stones apples peaches coins pens candles cards seeds bags jars socks shells stars chairs plates lemons blocks stamps boxes crayons nuts maps spoons pails tables flags wheels'.split():
    a,b=r.sample(range(4,36),2)
    c=r.randint(1,a+b-1)
    add(f'I have {a} {item}, get {b} more, then give away {c}. How many remain?',f'{a} + {b} − {c} = {a+b-c} {item}.')
    add(f'יש לי {a} ספרים וקיבלתי עוד {b}. כמה ספרים יש לי עכשיו?',f'{a} + {b} = {a+b} ספרים.')
    add(f'כמה זה {a} כפול {b}?',f'{a} × {b} = {a*b}.')
    add(f'{a*b} {item} are divided equally among {a} people. How many per person?',f'{a*b} ÷ {a} = {b} {item} per person.')
    add(f'What is {a}% of {b*100}?',f'{a} ÷ 100 × {b*100} = {a*b}.')
    add(f'A guide uses {a}% as an example. Our actual share spent on {item} is {b}%. Which share applies here?',f'Use {b}%. The {a}% figure belongs to the example.')
for i in range(60):
    a,b,c=r.sample('Alex Theo Mia Eyal Leah Sam Rosa Leo Eva Raj Ali Omar Ines Ari Cole Joy Ana Noa Kim Ray Kevin Lee Terry Rose Bill Mae Fern Jay'.split(),3)
    add(f'{a} is older than {b}. {b} is older than {c}. Who is the youngest?',f'{c} is the youngest because both {a} and {b} are older.')
    add(f'{a} arrived before {b}. {b} arrived before {c}. Who came first?',f'{a} came first.')
    add(f'I met {a} and {b}.','What happened next?',f'I meant {c}, not {b}. Who did I meet?',f'You met {a} and {c}.')
for item in """plan a weekend|How much time do you have, and what would you enjoy?
learn a language|Which language and where would you like to use it?
write an email|Who will read it, and what do you want them to do?
design an app|Who is it for, and what problem should it solve?
find a hobby|What kinds of activities have you enjoyed before?
build a habit|Which small action would you like to repeat?
start a garden|How much space and sunlight do you have?
cook a meal|Which ingredients do you have on hand?
plan a party|How many guests and what budget do you have?
make a video|Who is the audience, and what should they remember?
organize a room|What is hardest to find or put away?
start a business|Who would pay for the service, and why?
prepare for an interview|What role are you applying for?
write a story|Who is the main character and what do they want?
choose a laptop|What will you use it for, and what is your budget?
fix a bug|What did you expect, and what happened instead?
give a speech|Who will listen, and how long can you speak?""".splitlines():
    a,b=item.split('|')
    add(f'Help me {a}.',b)
    add(f'I want to {a}.','Would you like a plan or a question to start with?','A question please.',b)
seen={x.rsplit('\t',1)[0].lower() for x in all_rows}
for name in ['dev','test','devplus','hebrew','reason','talk']:
    for line in Path('dialogue/'+name+'.tsv').read_text().splitlines():
        k=line.rsplit('\t',1)[0].lower()
        assert k not in seen,k
        seen.add(k)
new=[]
r.shuffle(rows)
for x in rows:
    k=x.rsplit('\t',1)[0].lower()
    if k not in seen:
        new.append(x)
        seen.add(k)
new=new[:605]
assert len(new)==605
print(len(new),'new training rows')
Path('build/train7.tsv').write_text('\n'.join(new+r.sample(all_rows[:147],64))+'\n')
Path('build/dev7.tsv').write_text(Path('dialogue/dev.tsv').read_text().strip()+'\n'+Path('dialogue/devplus.tsv').read_text())
