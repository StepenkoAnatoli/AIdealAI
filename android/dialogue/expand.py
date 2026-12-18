"""Build original supervised conversation examples, including follow-ups."""
from pathlib import Path
import random
rng=random.Random(606)
rows=[]
def add(*parts):
    rows.append('\t'.join(parts))
def blocks(s):
    return [r.split('|') for r in s.strip().splitlines()]

for topic,definition,example in blocks("""
a budget|A budget is a plan for spending and saving money.|If you earn 100 and set aside 20, you have 80 left to spend.
an algorithm|An algorithm is a sequence of steps for solving a problem.|Sorting books alphabetically is one example.
a queue|A queue is a line where the first arrival usually goes first.|A printer can process jobs in the order they arrived.
a habit|A habit is something you do regularly, often without thinking.|Brushing your teeth after breakfast can become a habit.
friction|Friction resists movement between surfaces.|It helps your shoes grip the ground.
a shadow|A shadow forms where something blocks light.|Hold your hand in front of a lamp and look at the wall.
an orbit|An orbit is the path one object follows around another under gravity.|Earth orbits the Sun once a year.
a fraction|A fraction represents a number as one quantity divided by another.|One slice of a pizza cut into four equal pieces is one quarter.
an average|An arithmetic average is the sum of the values divided by how many there are.|The average of 2 and 6 is 4.
a median|The median is the middle value in sorted data, or the average of the middle two.|For 2, 3 and 40 the median is 3.
a prototype|A prototype is an early version built to test an idea.|A paper sketch can test the layout of a phone app.
a variable|A variable gives a name to a value in a program.|A game can store your score in a variable.
a backup|A backup is an extra copy you can restore if the original is lost.|Copy your photos to a separate drive and try opening them there.
a pixel|A pixel is one tiny element of a digital image.|Zoom in on a photograph to see the grid.
a network|A network connects devices so they can exchange information.|Your phone and laptop can share a home network.
a spreadsheet|A spreadsheet organizes data in rows and columns.|You could track weekly expenses and add them with a formula.
compound interest|Compound interest is interest earned on earlier interest as well as the original amount.|At 10% a year, 100 grows to 110 and then 121 in two years.
inflation|Inflation means prices in general rise over time.|The same basket of groceries may cost more than last year.
opportunity cost|Opportunity cost is the value of the best alternative you give up.|Spending the evening working may cost you time with friends.
a public good|A public good is hard to exclude people from using, and one person's use leaves it available to others.|Street lighting is a common example.
a compromise|A compromise is an agreement where each side gives up something.|Two friends who want different trips might choose a shorter visit to each place.
a stereotype|A stereotype is an oversimplified assumption about people in a group.|Assuming every older person dislikes technology is a stereotype.
a conflict of interest|A conflict of interest arises when a personal interest could influence a duty.|A judge in a contest might be related to a contestant.
a hypothesis|A hypothesis is a proposed explanation you can test.|You might predict that plants receiving more light will grow faster.
a feedback loop|A feedback loop feeds the result of a process back into that process.|A thermostat turns heating off when the room gets warm enough.
a drought|A drought is a prolonged shortage of water compared with usual conditions.|A long stretch of low rainfall can leave reservoirs nearly empty.
erosion|Erosion moves soil or rock from one place to another.|A river gradually carries away pieces of its banks.
a glacier|A glacier is a large body of ice that moves slowly under its own weight.|Some glaciers carve valleys through mountains.
a fossil|A fossil is a preserved trace or remains of an ancient organism.|A footprint in rock can be a fossil.
an echo|An echo is reflected sound you hear again.|Clap near a large wall and listen for the returning sound.
a constellation|A constellation is a named region of the sky often associated with a pattern of stars.|Orion is a familiar example.
a tide|A tide is a regular change in sea level driven mainly by the Moon and the Sun.|A beach may look wider at low tide.
a melody|A melody is a sequence of notes heard as a musical line.|The part of a song you hum is often its melody.
a simile|A simile compares things using words such as like or as.|Her voice was as soft as rain.
an adjective|An adjective describes a noun.|In the phrase blue door, blue is the adjective.
a synonym|A synonym is a word with a similar meaning to another word.|Quick and fast are often synonyms.
a verb|A verb can describe an action or a state.|In the sentence Birds fly, fly is the verb.
a biography|A biography tells the story of a person's life.|A book describing a scientist's childhood and discoveries is a biography.
a tradition|A tradition is a practice people pass down over time.|A family might cook the same meal every holiday.
a community|A community is a group connected by a place, interest or shared experience.|Neighbors who maintain a garden together form a community.
"""):
    add(rng.choice(['Explain ','What is ','Help me understand ','In simple terms, what is '])+topic+'?',definition+' '+example)
    add('Define '+topic+' in one sentence.',definition)
    add('Tell me about '+topic+'.',definition,rng.choice(['Give me an example.','What would that look like?','Can you illustrate it?']),example)

for need,question,detail,advice in blocks("""
a gift|Who is it for and what do they enjoy?|My brother loves cooking.|A small jar of an unusual spice and a handwritten recipe could make a thoughtful gift.
a book|What kind of story do you enjoy?|I like mysteries.|Try a short detective story. Do you prefer a cozy mystery or something darker?
a laptop|What will you use it for and what is your budget?|Mostly writing on the train.|Prioritize a comfortable keyboard, low weight and battery life. Try typing on it before buying.
a hobby|What sounds enjoyable, and how much time do you have?|Something quiet after work.|Try sketching an object on your desk for ten minutes each evening.
a movie|What mood are you in?|Something funny and light.|A short comedy could work. Do you prefer witty dialogue or physical humor?
a weekend plan|Would you rather stay in or go out?|Outside, without spending much.|Pack lunch and explore a walking trail or a public park with a friend.
a new skill|What would you like to be able to do?|Make websites.|Start with a single HTML page. Add a heading, an image and a link, then style it with CSS.
an app idea|Whose problem do you want to solve?|People who forget groceries.|Build a shared shopping list with a single button to mark an item as bought.
a logo|What is the name and what should it convey?|A calm tea shop called Mist.|Try a thin line drawing of steam above a cup and a simple green wordmark.
a meal|What ingredients do you have?|Pasta, garlic and oil.|Cook the pasta. Warm sliced garlic gently in oil and toss it with the pasta and a little cooking water.
a study plan|Which subject are you studying and when is the exam?|History in two weeks.|Make a timeline this week. Next week, explain each event from memory and check your gaps.
a schedule|Which commitments have fixed times?|I work from nine to five.|Protect your work hours first. What would you like to fit into the morning or evening?
a birthday idea|Who are you celebrating and what do they enjoy?|A friend who likes music.|Ask friends to send one song and a memory, then put them together in a playlist.
a way to relax|What usually helps you unwind?|Listening to music.|Pick a favorite album, put your phone aside and listen to one song without multitasking.
a new job|What work do you want and what experience do you have?|I want to move from retail to customer support.|Highlight examples of resolving customer complaints and explaining products clearly.
a presentation|Who will be listening and what should they take away?|My team needs to choose a project.|Compare two options on cost, time and impact. End with your recommendation and invite objections.
a message|Who will receive it and what do you want to say?|I need to cancel lunch with a friend.|I'm sorry, I can't make lunch today. Could we pick another day this week?
a name|What are you naming?|A rescue cat.|How about Maple, Pip or Olive?
a short story|What kind of story would you like?|A surprise in a garden.|Maya planted a button in the garden. By spring a tiny coat hung from every branch.
a way to save time|Which task takes up most of your day?|Answering repeated questions.|Write a short answer to the three most common questions and keep it handy. Personalize it before sending.
a travel plan|Where are you going and for how long?|One day in a city I've never visited.|Choose one neighborhood, one main attraction and a nearby place to eat. Leave time to wander.
a plan for tomorrow|What absolutely needs to happen tomorrow?|I have a report due at noon.|Draft the main points tonight. Finish the report first thing tomorrow and leave time to check it before noon.
a way to get organized|Which part of your routine feels most chaotic?|Getting out of the house.|Set out clothes and pack your bag the night before. Keep your keys by the door.
a game|How many people are playing?|Two of us, no equipment.|Try twenty questions. One person thinks of an object and the other asks up to twenty yes-or-no questions.
a pet|How much time and space can you offer?|I'm rarely home.|Consider volunteering at an animal shelter before committing to daily care.
"""):
    q=rng.choice(['I need ','Help me choose ','Suggest ','Can you help me with '])+need+'?'
    add(q,question)
    add(q,question,detail,advice)
    add("I'm looking for "+need+'. '+detail,advice)

for blunt,kind,short in blocks("""
Call me.|Could you give me a call when you have a moment?|Please call me.
Send the file.|Could you send me the file when you have a chance?|Please send the file.
Move your bag.|Would you mind moving your bag a little?|Please move your bag.
Check the date.|Could you double-check the date for me?|Please check the date.
Wait outside.|Would you mind waiting outside for a moment?|Please wait outside.
Explain that again.|Could you walk me through that once more?|Please explain it again.
Turn it down.|Would you mind lowering the volume a little?|Please lower the volume.
Close the window.|Could you close the window, please?|Please close the window.
Give me more time.|Would it be possible to have a little more time?|May I have more time?
Stop interrupting.|Could I finish my thought before we continue?|Please let me finish.
Show me the numbers.|Could you share the figures with me?|Please share the figures.
Fix the mistake.|Could you take another look and correct the mistake?|Please correct the mistake.
Come earlier.|Would you be able to arrive a little earlier?|Please arrive earlier.
Clean the table.|Could you wipe down the table when you're done?|Please clean the table.
Pay the invoice.|Could you please confirm when you can pay the invoice?|Please pay the invoice.
I disagree.|I see it differently. Can we compare our reasoning?|I see it differently.
I can't attend.|Thank you for inviting me. Unfortunately, I won't be able to attend.|Sorry, I can't attend.
You forgot the attachment.|I couldn't find the attachment. Could you resend it?|Please resend the attachment.
Don't be late.|I'd appreciate it if you could arrive on time.|Please be on time.
That's confusing.|I'm having trouble following that part. Could you clarify it?|Could you clarify that?
"""):
    q=rng.choice(['Make this polite. ','Say this more gently. ','Rewrite as a friendly message. '])+blunt
    add(q,kind)
    add(q,kind,'Shorter, please.',short)
    add('Shorten this message. '+kind,short)

for english,hebrew in blocks("""
Good evening|ערב טוב
See you tomorrow|נתראה מחר
Thank you very much|תודה רבה
How are you?|מה שלומך?
What time is it?|מה השעה?
I'm happy|אני שמח
Welcome|ברוך הבא
Good luck|בהצלחה
Where is the station?|איפה התחנה?
You're welcome|בבקשה
One moment|רגע אחד
I'm sorry|אני מצטער
Happy birthday|יום הולדת שמח
It's raining|יורד גשם
Sweet dreams|חלומות פז
See you soon|להתראות בקרוב
I don't know|אני לא יודע
Have a nice day|יום נעים
Can we talk?|אפשר לדבר?
Where are we?|איפה אנחנו?
I need help|אני צריך עזרה
It was nice to meet you|היה נעים להכיר אותך
Have a good weekend|סוף שבוע נעים
I understand|אני מבין
That's a good question|זו שאלה טובה
"""):
    add('How do I say "'+english+'" in Hebrew?',hebrew)
    add('Translate into English. '+hebrew,english)
    add('איך אומרים באנגלית '+hebrew+'?',english)

for name in 'Leah Ezra Rina Tom Ben Tali Alex Sasha Elior Noa Ella Oren Amir Leahna David Tara Jonah Dalia Adi Asher Dana Maya Neta Iris Yara'.split():
    add('Please call me '+name+'.','Nice to meet you, '+name+'.','What should you call me?',name+'.')
    add('My teammate is '+name+'.','What are you working on together?','Who is my teammate?','Your teammate is '+name+'.')
    add('My puppy is called '+name+'.','How old is '+name+'?','Remind me of the name.',name+'.')
    add('Write a greeting for '+name+'.','Hello, '+name+'!','Only the name in capital letters.',name.upper())
    add('I said my name was Chris.','Hi Chris!','Actually, call me '+name+'.','Thanks for correcting me, '+name+'.','What name do I use now?',name+'.')

for i,item in enumerate('notebooks bags trees birds chairs lamps tickets oranges books balls boxes flags spoons socks shirts cards keys bottles cups pens cookies coins stamps pots baskets'.split()):
    n=rng.randint(7,38)
    k=rng.randint(2,6)
    add(f'I had {n} {item} and gave away {k}. How many remain?',f'You have {n-k} {item} left.')
    add(f'There are {k} rows of {n} {item}. How many in all?',f'{k} × {n} = {n*k} {item}.')
    add(f'I have {n} {item}.','What would you like to do with them?',f'I found {k} more. How many now?',f'You now have {n+k} {item}.')
    add('Write the uppercase version of '+item+' and nothing else.',item.upper())

for issue,reply,question in blocks("""
I feel left out.|That hurts, especially when you wanted to be included.|What happened?
I'm starting over.|Starting over can feel unsettling. You can take this one decision at a time.|What would you like to keep from your previous experience?
I messed up an interview.|That's disappointing after putting yourself out there.|Which part would you like to practice?
I miss home.|It makes sense to miss familiar people and routines.|What do you miss most today?
I feel stuck at work.|That sounds frustrating. We can look at one part of it together.|What is getting in the way?
I miss my friend.|It sounds like they mean a lot to you.|Would you like to tell me about them?
I'm angry with my brother.|Family arguments can hurt. It's okay to take a pause before replying.|What started the disagreement?
My project failed.|I'm sorry. Losing something you worked on can hurt.|Do you want to talk about what happened or think about a next step?
Nobody listened to my idea.|It can be discouraging to speak up and feel unheard.|What did you want them to understand?
I have too much to do.|That sounds overwhelming. Let's narrow it down.|What has the earliest deadline?
I'm nervous about moving.|A move can bring excitement and worry at the same time.|What part of the move worries you most?
I got promoted!|Congratulations! That's worth celebrating.|What are you looking forward to in the new role?
I made my first sale!|Congratulations on your first customer!|How did they find you?
I finished my first book!|That's a huge milestone.|Which part are you proudest of?
I got into university!|Congratulations! You've put in real work to get here.|What are you planning to study?
I just moved here.|Welcome! Settling in can take time.|What would help you feel at home?
I don't know what I want.|It's okay to be unsure. We can start small.|What do you know you want less of?
I wish I were more confident.|Confidence can take time and practice.|Which situation would you like to feel more comfortable in?
I need someone to listen.|I'm here to listen. Take your time.|What's on your mind?
I had a great day!|I'm glad to hear that!|What was the highlight?
"""):
    add(issue,reply+' '+question)
    add('Just listen, no advice. '+issue,reply)
    add(issue,'Would you like to talk about it?','Yes, ask me something.',question)

source=Path('dialogue/train.tsv').read_text().splitlines()+Path('dialogue/conversation.tsv').read_text().splitlines()
rng.shuffle(rows)
all_rows=source+rows
contexts=[s.rsplit('\t',1)[0].strip().lower() for s in all_rows]
assert len(set(contexts))==len(contexts)==762
for split in ['dev','test']:
    held=[line.rsplit('\t',1)[0].strip().lower() for line in Path('dialogue/'+split+'.tsv').read_text().splitlines()]
    assert not set(held).intersection(contexts),set(held).intersection(contexts)
Path('build').mkdir(exist_ok=True)
Path('build/train6.tsv').write_text('\n'.join(all_rows)+'\n')
print(len(all_rows),'training responses')
