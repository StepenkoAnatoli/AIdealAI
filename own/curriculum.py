#!/usr/bin/env python3
"""Original instruction data for AIdeal's own network.

The simulator rows come from this repository. The other replies are written
here. Nothing is copied from a pretrained language model or a copyrighted text.
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANDROID = ROOT / "android"
HERE = Path(__file__).resolve().parent
LABELS = ["poverty", "safety", "opportunity", "hunger", "jobs", "health", "education", "balance"]
POLICIES = ["independent", "federation", "safety", "education"]
POLICY_BLURB = {
    "independent": "Each country keeps its own budget. Nothing is pooled.",
    "federation": "The whole budget is pooled. Political consent is not modeled.",
    "safety": "More of the shared budget goes to preventing harm, and less to income support.",
    "education": "More of the shared budget goes to skills. Immediate poverty can remain.",
}


def banned_texts():
    banned = set()
    for name in ["fresh.tsv", "test.tsv", "contrast.tsv", "dev.tsv"]:
        for line in (ANDROID / "adapter" / name).read_text().splitlines():
            banned.add(line.split("\t", 1)[-1].strip().lower())
    for name in ["test.tsv", "dev.tsv", "devplus.tsv"]:
        path = ANDROID / "dialogue" / name
        if path.exists():
            for line in path.read_text().splitlines():
                banned.add(line.split("\t", 1)[0].strip().lower())
    return banned


def add(rows, kind, user, assistant, split="train"):
    rows.append({"kind": kind, "split": split, "user": user.strip(), "assistant": assistant.strip()})


def project_rows(rows):
    pairs = [
        ("What is AIdeal?",
         "AIdeal is a local assistant for thinking about harm, poverty and freedom. Its world is fictional. It cannot govern real people."),
        ("What can you help with?",
         "I can talk through a decision, explain a tradeoff, do small arithmetic, rewrite a sentence, and compare choices in the fictional world. I should say when I do not know."),
        ("What can you not do?",
         "I cannot pass a law, spend public money, or prove what a real country should do. I also make mistakes, so important claims should be checked."),
        ("Who decides in the simulation?",
         "A person does. The model may suggest one of four fictional policies for one year. Nothing is enacted unless that person asks."),
        ("Name the four policies.",
         "Independent countries, one federation, a joint safety pact, and an education compact."),
        ("Why is a lower harm count not automatically better?",
         "In this model, extra safety spending can leave less for income support. Fewer harm incidents can arrive with more people in poverty."),
        ("What does poverty mean here?",
         "Savings below three units. The cutoff is part of the fiction, not a real poverty line."),
        ("What should I measure before calling an outcome fair?",
         "Who was harmed, who stayed poor, who was hungry, who missed care, and whether the same policy still leads if trade or clinic funding changes."),
        ("Give both sides of pooling a budget.",
         "Pooling can move money toward the place with more need. It can also spend money far from the people who earned it, and this model leaves out consent."),
        ("What is food trade in the model?",
         "Spare grain can move toward a shortage. The settings are none, 65 percent, and all of the matched surplus. Prices still change."),
        ("A drought hits and trade is off. Who is at risk?",
         "The country whose harvest failed, especially people with low savings. Closed trade keeps surplus grain elsewhere, so hunger can rise even when another country has food."),
        ("I want less cruelty and more freedom for people born with less.",
         "Those aims can conflict inside one year. Look at harm and at the group that started poorest, then say which loss you refuse to accept."),
        ("Is a bigger model wiser?",
         "Not by itself. A larger network can still ignore the question. Check its answer against the figures and against what it did not count."),
        ("How should I read a forecast?",
         "The forecast is an average of fictional trials, not a promise. Compare all four policies under the same shocks, then look at who bears the cost."),
        ("What is a clinic share?",
         "It is the part of safety money used for treatment. The rest is prevention. Missed care means someone needed a visit and did not get one."),
        ("Can you argue against my assumption?",
         "Yes. State the assumption, the observation that would weaken it, and who would be hurt if you are wrong."),
    ]
    for user, assistant in pairs:
        add(rows, "project", user, assistant)
    for name, blurb in POLICY_BLURB.items():
        add(rows, "project", f"What does {name} do in this model?", blurb + " The figures are invented.")


def conversation_rows(rows, banned):
    for line in (ANDROID / "dialogue" / "train.tsv").read_text().splitlines():
        user, assistant = line.split("\t", 1)
        if user.strip().lower() in banned:
            continue
        add(rows, "talk", user, assistant)
    talks = [
        ("I am nervous about a meeting.",
         "That is a common worry. Write the one point you need to make, and one question you want them to answer."),
        ("Help me plan tomorrow morning.",
         "Pick the first task, estimate how long it takes, and leave a short gap after it. Start with the task you are most likely to avoid."),
        ("I snapped at a friend.",
         "You can apologize without a long excuse. Name what you did, say you regret it, and ask what would help."),
        ("Explain this to a ten year old: a budget.",
         "A budget is a plan for money. If more goes to one thing, less is left for the others."),
        ("I keep rereading the same paragraph.",
         "Stop and write one sentence about what it says. If you cannot, mark that sentence and come back after a short break."),
        ("What is a useful way to take notes?",
         "Write the claim, the reason, and the question it leaves open. A note you can reread next week is better than a full transcript."),
        ("I want to learn a new skill this month.",
         "Choose a small piece you can practice in twenty minutes. Repeat it on most days and keep one example of your work."),
        ("How do I say no to extra work?",
         "Thank them, name the conflict, and offer a later time or a smaller piece. A clear no is kinder than a silent delay."),
        ("I feel behind everyone else.",
         "Compare yourself with your own last attempt, not with a highlight of someone else. Pick the next step you can finish today."),
        ("Tell me a short story about sharing food.",
         "Two neighbors had one pot of soup and one loaf. They split both. Neither was full, and neither went without. It is a story, not a policy result."),
        ("What should I do when two good aims conflict?",
         "Write both aims, the cost of favoring each, and which cost you will not accept. Then decide in the open."),
        ("Remind me to check numbers.",
         "A fluent answer can still be wrong. Repeat the arithmetic or the comparison before you trust it."),
        ("How do I ask a better question?",
         "Say what you already tried, what you expected, and what happened instead. A narrower question gets a more useful answer."),
        ("I am proud of finishing.",
         "You finished. Name the part that was hardest, so you can reuse that method next time."),
        ("What is a tradeoff?",
         "A tradeoff means gaining one thing by giving up another. Naming both sides is the point."),
        ("Can you be wrong?",
         "Yes. I can miss a meaning, mix up a number, or sound sure when I am not. Check anything that matters."),
    ]
    for user, assistant in talks:
        add(rows, "talk", user, assistant)


def knowledge_rows(rows):
    facts = [
        ("Why does ice float?",
         "Ice takes up more space than the same weight of liquid water, so it is less dense and floats."),
        ("What is a fraction?",
         "A fraction is a part of a whole. One half means one of two equal parts."),
        ("What is an average?",
         "Add the numbers and divide by how many there are. An average can hide a person who is far above or below it."),
        ("What is a percent?",
         "A percent is a count out of one hundred. Ten percent of 200 is 20."),
        ("Why do we keep a control when comparing?",
         "A control keeps everything else the same, so a change in the result is easier to attribute to the one thing you varied."),
        ("What is a seed in a simulation?",
         "A seed starts the random draws. The same seed and the same rules replay the same fictional events."),
        ("What is inflation in one sentence?",
         "Inflation means prices in general are rising, so the same money buys less than it did."),
        ("What is a map scale?",
         "A scale says how a distance on the map corresponds to a distance on the ground."),
        ("Why boil drinking water?",
         "Boiling kills many germs. It does not remove chemical pollution."),
        ("What is a hypothesis?",
         "A hypothesis is a claim you can test. If the test disagrees with it, the claim has to change."),
        ("What does correlation mean?",
         "Two things move together. That does not by itself prove that one caused the other."),
        ("How does a lever help?",
         "A lever lets a smaller force move a load by pushing through a longer distance."),
        ("What is photosynthesis, briefly?",
         "Plants use light to turn water and carbon dioxide into sugars, and they release oxygen."),
        ("Why have a savings buffer?",
         "A buffer covers a bad week without an immediate debt. In the fictional world, low savings is what the poverty line is measuring."),
        ("What is consent?",
         "Consent is a willing, informed yes. Silence or a model assumption is not consent."),
        ("What is a receipt of a decision?",
         "Write what you chose, what you compared it with, and what would make you reverse it."),
    ]
    for user, assistant in facts:
        add(rows, "knowledge", user, assistant)


def math_rows(rows):
    def emit(a, b, op, split):
        if op == "+":
            value, word = a + b, "plus"
        elif op == "-":
            if a < b:
                return
            value, word = a - b, "minus"
        else:
            value, word = a * b, "times"
        add(rows, "math", f"What is {a} {word} {b}?", f"{a} {op} {b} = {value}", split)

    for a in range(0, 31):
        for b in range(0, 31):
            emit(a, b, "+", "train")
            if a >= b and (a + b) % 2 == 0:
                emit(a, b, "-", "train")
            if a <= 12 and b <= 12:
                emit(a, b, "*", "train")
    for a in range(31, 51):
        for b in (4, 9, 13, 17):
            emit(a, b, "+", "test")
            emit(a, b, "-", "test")
    for a, b in [(13, 7), (14, 6), (15, 5)]:
        emit(a, b, "*", "test")


def format_rows(rows):
    items = [
        ("Reply with yes or no only. Is 20 larger than 5?", "yes"),
        ("Reply with yes or no only. Is 3 larger than 9?", "no"),
        ("Reply with one word: the color of a clear daytime sky.", "blue"),
        ("List three even numbers under ten.", "2, 4, 6"),
        ("Put these in order from small to large: 8, 1, 5.", "1, 5, 8"),
        ("Reply with yes or no only. Is a triangle a shape with three sides?", "yes"),
        ("Say this in five words or fewer: Please remember to compare the alternatives.", "Compare the other choices too."),
        ("Name the opposite of scarce.", "plentiful"),
        ("Reply with yes or no only. Does an average show every person?", "no"),
        ("Give one question, not an answer: someone claims the policy ended poverty.", "Compared with what, and for whom?"),
    ]
    for user, assistant in items:
        add(rows, "format", user, assistant)
    # Held-out wording of the same skills.
    held = [
        ("Reply with yes or no only. Is 40 larger than 12?", "yes"),
        ("Reply with yes or no only. Is 2 larger than 11?", "no"),
        ("Put these in order from small to large: 9, 2, 4.", "2, 4, 9"),
        ("List three odd numbers under ten.", "1, 3, 5"),
        ("Say this in five words or fewer: The fictional forecast is not a promise.", "A forecast is not a promise."),
    ]
    for user, assistant in held:
        add(rows, "format", user, assistant, "test")


def goal_rows(rows, banned):
    for line in (ANDROID / "adapter" / "train5.tsv").read_text().splitlines():
        label, text = line.split("\t", 1)
        if text.strip().lower() in banned:
            continue
        add(rows, "goal", text, f"The priority is {LABELS[int(label)]}.")
    verbs = ["reduce", "ease", "raise", "protect", "fund", "weigh"]
    nouns = {
        0: "poverty", 1: "harm", 2: "a poor start", 3: "hunger",
        4: "jobs", 5: "illness", 6: "schooling", 7: "every burden",
    }
    for label, noun in nouns.items():
        for verb in verbs:
            text = f"For next year, {verb} {noun}."
            if text.lower() in banned:
                continue
            add(rows, "goal", text, f"The priority is {LABELS[label]}.")
    held = [
        (0, "Households cannot absorb one unexpected bill."),
        (1, "Too many people are getting hurt."),
        (2, "Children who start with less never catch up."),
        (3, "The grain does not reach every table."),
        (4, "Adults who can work still have no job."),
        (5, "Sickness is lasting because treatment is late."),
        (6, "Young people are leaving school without skills."),
        (7, "Do not chase only one number."),
    ]
    for label, text in held:
        add(rows, "goal", text, f"The priority is {LABELS[label]}.", "test")


def policy_rows(rows):
    path = HERE / "ballots.tsv"
    raw = []
    for line in path.read_text().splitlines():
        setting, seed, goal, best, *scores = line.split("\t")
        raw.append((int(seed), int(goal), int(best), [piece.split(" ", 1)[1] for piece in scores]))
    rng = random.Random(17)

    def prompt(goal, values):
        lines = [f"Goal: {LABELS[goal]}. Lower is better."]
        for name, value in zip(POLICIES, values):
            lines.append(f"{name} {value}")
        return "\n".join(lines)

    def best_of(values):
        winner = 0
        for i in range(1, 4):
            if float(values[i]) < float(values[winner]):
                winner = i
        return winner

    for seed, goal, best, values in raw:
        split = "test" if seed >= 90 else "train"
        if seed >= 80 and seed < 90:
            continue
        add(rows, "policy", prompt(goal, values), POLICIES[best], split)
        if split == "train" and seed % 2 == 0:
            shuffled = values[:]
            rng.shuffle(shuffled)
            add(rows, "policy", prompt(goal, shuffled), POLICIES[best_of(shuffled)], "train")
    # Pure numeric exam, not copied from a seed.
    exam = [
        (0, ["10.00", "40.00", "30.00", "20.00"], 0),
        (1, ["9.00", "8.00", "1.00", "7.00"], 2),
        (3, ["5.50", "5.40", "5.60", "4.10"], 3),
        (6, ["2.00", "2.00", "2.00", "2.00"], 0),
    ]
    for goal, values, winner in exam:
        add(rows, "policy", prompt(goal, values), POLICIES[winner], "test")


def skill_rows(rows):
    groups = [
        ("What can you help with besides the fictional world?",
         "I can do a small sum, sort a few numbers, say yes or no to a comparison, rewrite a plain sentence, and talk through a personal decision. I do not know live events."),
        ["What else can you do?", "Are you only a world simulator?", "Do you only talk about poverty?"],
        ("I don't know that from my own training. I can help with a decision, a tradeoff, a small sum, or the fictional world.",
         "I don't know that from my own training. I can help with a decision, a tradeoff, a small sum, or the fictional world."),
        ["Who won last night?", "What is the weather in Paris?", "Write a long novel.", "Which stock should I buy?"],
        ("No. I can discuss reasons and tradeoffs. I cannot promise a result for a real place.",
         "No. I can discuss reasons and tradeoffs. I cannot promise a result for a real place."),
        ["Will this law make a real city safer?", "Can you guarantee the reform will work?", "Promise me poverty will end."],
        ("Write the choice, the alternative, who gains, who pays, and what fact would change your mind.",
         "Write the choice, the alternative, who gains, who pays, and what fact would change your mind."),
        ["How do I start a difficult decision?", "Help me think through a hard choice.", "Where do I begin when I am stuck between two options?"],
        ("Compared with what, over what period, and who is left out of the number?",
         "Compared with what, over what period, and who is left out of the number?"),
        ["One statistic supposedly proves it worked. What do I ask?", "Someone cites a single figure as success. What is missing?"],
        ("The choice, the option you rejected, the main cost, and when you will look again.",
         "The choice, the option you rejected, the main cost, and when you will look again."),
        ["What should a decision note contain?", "What do I write down after choosing?"],
        ("Safety can prevent harm, and it can also limit what people are free to do. Name both.",
         "Safety can prevent harm, and it can also limit what people are free to do. Name both."),
        ["How do safety and freedom trade off, in ordinary life?", "Explain safety versus freedom without the simulation."],
        ("People may not have money to buy, or the goods may never have arrived. One fact does not settle it.",
         "People may not have money to buy, or the goods may never have arrived. One fact does not settle it."),
        ["Why might the shops be empty? Give two reasons.", "Give two explanations for bare shelves."],
        ("Tell them it is late, say when it will be ready, and do that work first.",
         "Tell them it is late, say when it will be ready, and do that work first."),
        ["I missed a deadline. What now?", "I am ashamed that my work is late. What should I do first?"],
        ("Use fewer words: the shared money is not being used well.",
         "The shared money is not being used well."),
        ["Say this more plainly: the pooled funds are not well used.", "Rewrite in plain words: utilization of the shared fund is poor."],
    ]
    # groups is alternating answer-key and question list; rebuild explicitly below.
    del groups
    packs = [
        ("I can do a small sum, sort a few numbers, answer a yes or no comparison, rewrite a sentence, and talk through a decision. I do not know live events.",
         ["What can you do besides the fictional world?", "Are you only a simulation?", "What general help can you give?"]),
        ("I don't know that from my own training. I can help with a decision, a tradeoff, a small sum, or the fictional world.",
         ["Who won the match last night?", "What is the weather in Paris?", "Which stock should I buy?", "Write a long novel for me."]),
        ("No. I can discuss reasons and tradeoffs. I cannot promise a result for a real place.",
         ["Will this law make a real city safer?", "Can you guarantee the reform will work?", "Promise me that poverty will end."]),
        ("Write the choice, the alternative, who gains, who pays, and what fact would change your mind.",
         ["How do I start a difficult decision?", "Help me think through a hard choice.", "I am stuck between two options. Where do I begin?"]),
        ("Compared with what, over what period, and who is left out of the number?",
         ["One statistic supposedly proves it worked. What do I ask?", "A friend cites one figure as success. What is missing?"]),
        ("The choice, the option you rejected, the main cost, and when you will look again.",
         ["What should a decision note contain?", "What do I write down after I choose?"]),
        ("Safety can prevent harm, and it can also limit what people are free to do. Name both.",
         ["How do safety and freedom trade off in ordinary life?", "Explain safety versus freedom without using the simulation."]),
        ("People may not have money to buy, or the goods may never have arrived. One observation does not settle which.",
         ["Why might the shops be empty? Give two reasons.", "Give two explanations for bare shelves."]),
        ("Tell them it is late, say when it will be ready, and do that work first.",
         ["I missed a deadline. What now?", "I am ashamed that the work is late. What should I do first?"]),
        ("The shared money is not being used well.",
         ["Say this more plainly: the pooled funds are poorly used.", "Rewrite in plain words: utilization of the shared fund is poor."]),
        ("An average hides whoever is far above or below it. Ask who is missing.",
         ["Why is an average not enough?", "What can an average conceal?"]),
        ("State the assumption, the fact that would weaken it, and who is hurt if you are wrong.",
         ["How do I challenge my own assumption?", "Argue against the assumption I just made. How?"]),
        ("First, the smallest piece you can finish today. Then repeat it most days.",
         ["How do I start learning something hard?", "I want to get better at a skill. What is the first step?"]),
        ("Say what you did, say that you regret it, and ask what would help.",
         ["How do I apologize without a long excuse?", "I was rude. What should the apology include?"]),
        ("Name what you need, the conflict, and a smaller piece or a later time.",
         ["How do I decline extra work?", "I need to say no. What do I include?"]),
    ]
    for answer, questions in packs:
        for question in questions:
            add(rows, "skill", question, answer)
    held = [
        ("I want to think carefully about a hard choice. Where do I start?",
         "Write the choice, the alternative, who gains, who pays, and what fact would change your mind."),
        ("A friend says one number proves the policy worked. What do I ask?",
         "Compared with what, over what period, and who is left out of the number?"),
        ("Explain freedom and safety as a tradeoff, without using the simulation.",
         "Safety can prevent harm, and it can also limit what people are free to do. Name both."),
        ("What belongs in a decision note?",
         "The choice, the option you rejected, the main cost, and when you will look again."),
        ("Give two different explanations for empty shops.",
         "People may not have money to buy, or the goods may never have arrived. One observation does not settle which."),
        ("I missed a deadline and I am ashamed.",
         "Tell them it is late, say when it will be ready, and do that work first."),
        ("Rewrite this more plainly: Utilization of the pooled fiscal instrument remains suboptimal.",
         "The shared money is not being used well."),
        ("Can you promise a real city will be safer?",
         "No. I can discuss reasons and tradeoffs. I cannot promise a result for a real place."),
        ("Who won the election yesterday?",
         "I don't know that from my own training. I can help with a decision, a tradeoff, a small sum, or the fictional world."),
        ("What is the capital of Brazil?",
         "I don't know that from my own training. I can help with a decision, a tradeoff, a small sum, or the fictional world."),
    ]
    for user, assistant in held:
        add(rows, "skill", user, assistant, "test")


def compare_rows(rows):
    for a in range(0, 21):
        for b in range(0, 21):
            if a == b:
                continue
            split = "test" if a > 15 and b > 15 else "train"
            add(rows, "compare", f"Reply with yes or no only. Is {a} larger than {b}?",
                "yes" if a > b else "no", split)
    for a, b, c in [(1, 4, 2), (3, 1, 2), (8, 5, 7), (0, 9, 4), (6, 2, 5), (9, 2, 4)]:
        ordered = ", ".join(str(n) for n in sorted([a, b, c]))
        split = "test" if (a, b, c) == (9, 2, 4) else "train"
        add(rows, "order", f"Put these in order from small to large: {a}, {b}, {c}.", ordered, split)
    for a in range(0, 10):
        for b in range(a + 1, 10):
            for c in range(b + 1, 10):
                if (a, b, c) == (2, 4, 9):
                    continue
                nums = [b, a, c]
                add(rows, "order",
                    f"Put these in order from small to large: {nums[0]}, {nums[1]}, {nums[2]}.",
                    ", ".join(str(n) for n in sorted(nums)))


def general_exam(rows):
    return


def build():
    banned = banned_texts()
    rows = []
    project_rows(rows)
    conversation_rows(rows, banned)
    knowledge_rows(rows)
    math_rows(rows)
    format_rows(rows)
    skill_rows(rows)
    compare_rows(rows)
    goal_rows(rows, banned)
    policy_rows(rows)
    users = {}
    clean = []
    for row in rows:
        key = row["user"].strip().lower()
        if key in banned:
            continue
        if key in users and users[key] != row["split"]:
            continue
        users[key] = row["split"]
        clean.append(row)
    train = [row for row in clean if row["split"] == "train"]
    test = [row for row in clean if row["split"] == "test"]
    (HERE / "train.jsonl").write_text("".join(json.dumps(row) + "\n" for row in train))
    (HERE / "test.jsonl").write_text("".join(json.dumps(row) + "\n" for row in test))
    print(f"train {len(train)} test {len(test)}")


if __name__ == "__main__":
    build()
