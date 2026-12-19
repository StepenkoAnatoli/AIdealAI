"""Generate synthetic bilingual examples and select short, parallel MASSIVE requests."""
from pathlib import Path
import sys, json, random, re, tarfile, hashlib
from extend7 import new, all_rows
root=Path(sys.argv[1])
rng=random.Random(808)
training=[]
def add(*row):
    training.append('\t'.join(row))
for line in """plan a lesson|מי ילמד ומה חשוב להבין בסוף השיעור?|לתכנן שיעור|Who is learning, and what should they understand by the end?
prepare a budget|מה ההכנסה ואילו הוצאות קבועות יש לך?|להכין תקציב|What income and recurring costs should we include?
organize a trip|לאן נוסעים ולכמה זמן?|לארגן טיול|Where are you going and for how long?
write a letter|למי מיועד המכתב ומה המסר העיקרי?|לכתוב מכתב|Who is it for, and what is your main message?
learn Hebrew|באילו מצבים חשוב לך לדבר עברית?|ללמוד עברית|Where would you like to use Hebrew?
make a difficult decision|מה האפשרויות ומה הכי חשוב לך?|לקבל החלטה קשה|What are the options, and what matters most to you?
prepare for a meeting|מה היית רוצה להשיג בפגישה?|להתכונן לפגישה|What would make the meeting useful?
choose a present|למי המתנה ומה מעניין אותם?|לבחור מתנה|Who is the gift for, and what do they enjoy?
start a conversation|עם מי ועל מה היית רוצה לדבר?|להתחיל שיחה|Who would you like to talk to, and about what?
improve my writing|יש לך פסקה קצרה שנוכל לערוך יחד?|לשפר את הכתיבה שלי|Can you share a short paragraph we can revise together?
understand a graph|מה מראים הצירים ובאילו יחידות?|להבין גרף|What do the axes measure, and in which units?
learn programming|מה הדבר הראשון שהיית רוצה לבנות?|ללמוד תכנות|What would you like to build first?
check a claim|מה הטענה ומה המקור שלה?|לבדוק טענה|What does the claim say, and where did it come from?
compare two cities|אילו שתי ערים ומה חשוב לך להשוות?|להשוות בין שתי ערים|Which two cities and which measures should we compare?
support a friend|מה עובר על החבר ואיזו עזרה הוא רוצה?|לעזור לחבר|What are they going through, and what support do they want?
save money|מה היעד שלך וכמה זמן עומד לרשותך?|לחסוך כסף|What is your savings goal and your time frame?
resolve a disagreement|על מה אתם מסכימים ואיפה המחלוקת?|לפתור מחלוקת|What do you agree on, and where do you differ?
plan a project|מה התוצאה הרצויה וכמה זמן יש לך?|לתכנן פרויקט|What would success look like, and how much time do you have?
understand the news|על איזו כתבה מדובר ומתי פורסמה?|להבין את החדשות|Which story and publication date do you mean?
start volunteering|מה מעניין אותך וכמה זמן פנוי יש לך?|להתחיל להתנדב|What interests you, and how much time can you offer?""".splitlines():
    en,hans,he,ans=line.split('|')
    for a in ['Could you help me ','I need to ','Where do I begin if I want to ','Help me figure out how to ']: add(a+en+'?',ans)
    for a in ['אני צריך עזרה כדי ','אפשר לעזור לי ','אני רוצה ','איך אפשר ']: add(a+he+'?',hans)
    add('I want to '+en+'.','Would you like a few ideas or a question?','Just one question.',ans)
    add('אני רוצה '+he+'.','להציע רעיונות או לשאול שאלה?','רק שאלה.',hans)
for word,h in zip('drought rights opinion harvest income price school evidence equality opportunity cooperation freedom care fairness education housing trust employment data tax water food research memory source decision'.split(),
'בצורת זכויות דעה יבול הכנסה מחיר בית־ספר ראיות שוויון הזדמנות שיתוף־פעולה חופש טיפול הוגנות חינוך דיור אמון תעסוקה נתונים מס מים מזון מחקר זיכרון מקור החלטה'.split()):
    h=h.replace('־',' ')
    add('איך אומרים '+word+' בעברית?',h)
    add('How do you say '+h+' in English?',word)
    add('Translate the word '+word+' into Hebrew.',h)
    add('מה פירוש המילה '+h+' באנגלית?',word)
for person in 'ליאור נדב דניאל גיא מאיה יעל תמר מיכל רוני שירה רועי אלון נועה יוסי שחר נטע'.split():
    for city in ['יפו','חיפה','אשדוד','עכו','נתניה']:
        add('קוראים לי '+person+' ואני גר בעיר '+city+'.','נעים להכיר, '+person+'.','מה השם שלי?',person+'.')
        add('אני גרה בעיר '+city+' ושמי '+person+'.','נעים להכיר.','איפה אני גרה?',city+'.')
for i in range(72):
    b=rng.randint(10,100);p=rng.randint(1,b);k=rng.randint(1,60)
    add(f'I had {b} dollars and spent {p}. Can I spend {k} more?',f'{b} - {p} = {b-p}. '+('Yes.' if b-p>=k else 'No.'))
    add(f'היו לי {b} שקלים והוצאתי {p}. כמה נשאר לי?',f'נשארו לך {b-p} שקלים.')
    add(f'The rate rose from {p}% to {b}%. How many percentage points?',f'{b-p} percentage points.')
for topic in 'rainfall enrolment spending employment income savings prices rent attendance wages travel trade investment production trust literacy graduation cooperation crop-yields demand tuition'.split():
    for cause in ['a new policy','a change in leadership','a new project']:
        add(f'We saw higher {topic} after {cause}. Does that prove it worked?',rng.choice(['No. What else changed at the same time?','Timing alone cannot establish cause. Compare similar groups over time.','What happened in comparable places without the change?']))
        add(f'What is the latest figure for {topic} here?', 'Which location and time period do you mean? I have no live data.')
# CC BY 4.0. Parallel translations only, never act on a request.
src=root/'massive.tgz'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='4cba5faa11c71437928e17cb1b9b3d8b8e727e7ea363a3a9a8045e19c0491577'
with tarfile.open(src) as t:
    def part(locale):
        return {r['id']:r['utt'] for r in map(json.loads,t.extractfile('1.1/data/'+locale+'.jsonl'))
            if r['partition']=='train' and r['scenario'] in ['weather','datetime','alarm','calendar','music','lists','audio','cooking'] and 7<len(r['utt'])<35}
    en,he=part('en-US'),part('he-IL')
pairs=[i for i in sorted(en.keys() & he.keys()) if re.fullmatch('[א-ת ?]+',he[i]) and re.fullmatch('[a-z ?]+',en[i])]
chosen=rng.sample(pairs,190)
for i in chosen:
    add('Translate into Hebrew: '+en[i],he[i])
    add('תרגם לאנגלית: '+he[i],en[i])
# Rehearse a sample of the earlier adapter data.
replay=rng.sample(all_rows+new,220)
def key(x):return x.rsplit('\t',1)[0].strip().lower()
used={key(x) for x in all_rows+new}
for name in ['dialogue/test','dialogue/reason','dialogue/talk','dialogue/hebrew','build/dev7','build/external']:
    used.update(map(key,Path(name+'.tsv').read_text().splitlines()))
rows=[]
for x in training:
    if key(x) not in used: rows.append(x);used.add(key(x))
print('new',len(rows),'replay',len(replay))
rng.shuffle(rows)
Path('build/train8.tsv').write_text('\n'.join(rows+replay)+'\n')
