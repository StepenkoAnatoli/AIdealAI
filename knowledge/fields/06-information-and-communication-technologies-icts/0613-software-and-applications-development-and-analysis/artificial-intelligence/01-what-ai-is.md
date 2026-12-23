---
title: What artificial intelligence is
subject: 0613/artificial-intelligence
order: 1
levels: [3, 6]
sources: [wikipedia-en, d2l, arxiv]
further_reading: [artint-3e, mit-ocw]
---
# What artificial intelligence is

Artificial intelligence (AI) is the part of computer science that builds systems which do things we would call intelligent if a person did them, such as reasoning, planning, understanding language and learning. This lesson explains how people define AI, tells the story of the field from Alan Turing's 1950 paper to today's large language models, compares the two great traditions (hand-written rules and learning from data), and introduces search and planning, the oldest tools in the AI toolbox. Knowing this background helps you judge new claims about AI calmly: most "new" ideas have a long history, and most past hype cycles ended in a period of disappointment.

## Defining intelligence and AI

There is no single agreed definition of intelligence, so there is no single definition of AI either. Textbooks usually sort definitions along two questions:

| | Measured against people | Measured against an ideal |
|---|---|---|
| **About thinking** | Does the system think the way humans think? | Does it reason correctly, by the rules of logic and probability? |
| **About behaviour** | Does it act in ways we can't tell apart from a human? | Does it act to get the best expected result? |

Most modern AI work sits in the bottom-right cell and treats an AI system as an **agent**: something that perceives its environment (through sensors, text input, a camera) and acts on it (by moving, answering, recommending) in order to achieve goals. A thermostat is a very simple agent; a chess program or a phone assistant is a more capable one. Poole and Mackworth's textbook builds the whole subject around such "computational agents".

Two more distinctions are useful:

- **Narrow AI** does one task or a family of tasks (translate text, detect tumours in scans, play Go). Everything deployed today is narrow in some sense, although large language models are much broader than earlier systems.
- **General AI** (AGI) would match or exceed people across almost all intellectual tasks. Whether and when this could happen is debated (see lesson 5).

"AI" is also a moving label: route-finding and spam filtering were once AI research problems, but once something works reliably people tend to stop calling it AI (the "AI effect").

## From Turing to Dartmouth: the field is born

In 1950 the British mathematician Alan Turing published "Computing Machinery and Intelligence" in the journal *Mind*. Instead of arguing about the vague question "Can machines think?", he proposed a test he called the imitation game, now known as the **Turing test**: a human judge exchanges typed messages with a hidden person and a hidden machine; if the judge cannot reliably tell which is which, the machine has done something impressive. He also suggested building a "child machine" and teaching it, an early form of the idea behind machine learning.

The name "artificial intelligence" comes from a proposal written in 1955 by John McCarthy, Marvin Minsky, Nathaniel Rochester and Claude Shannon. It asked for funding for a summer research project at Dartmouth College, held in 1956, on the guess that every feature of learning and intelligence could in principle be described exactly enough for a machine to imitate it. The workshop is usually treated as the founding event of AI as a field.

Early results were exciting:

- **Logic Theorist** (Allen Newell, Herbert Simon and J. C. Shaw, 1955 to 1956) proved theorems from *Principia Mathematica* by searching through possible proof steps.
- **The perceptron** (Frank Rosenblatt, 1958) was a simple artificial neuron that learned to classify patterns from examples, the ancestor of today's neural networks.
- **ELIZA** (Joseph Weizenbaum at MIT, mid-1960s) imitated a psychotherapist with simple pattern-matching rules. Some users became attached to it although it understood nothing, a warning that still applies to chatbots.
- **Shakey** (Stanford Research Institute, late 1960s) was a mobile robot that could plan its own actions. The project produced the A* search algorithm (1968) and the STRIPS planning language, both explained below.

## Booms and winters

AI has gone through cycles of optimism, heavy investment, disappointment and funding cuts. The cold periods are called **AI winters**. Historians disagree about how deep the winters were (some argue research carried on steadily and only the hype fell), but the broad pattern is widely accepted.

- **1969**: Minsky and Papert's book *Perceptrons* showed that a single-layer perceptron cannot learn some simple functions, such as XOR. Interest in neural networks fell.
- **1973**: The Lighthill report, written for the UK government, judged that AI had failed to meet its promises. UK funding was cut sharply.
- **1974 to about 1980**: The first AI winter. US and UK funders stopped paying for open-ended AI research.
- **1980s**: The boom of **expert systems**, programs that encode the knowledge of human specialists as if-then rules. R1 (later called XCON), finished at Carnegie Mellon in 1980, configured computer orders for Digital Equipment Corporation.
- **1986**: Rumelhart, Hinton and Williams popularised **backpropagation**, a way to train neural networks with several layers (the method itself had been found earlier by others).
- **1987 onwards**: The Lisp machine market collapsed and expert systems proved costly to maintain. A second winter lasted into the early 1990s.
- **1997**: IBM's Deep Blue beat world chess champion Garry Kasparov 3½ to 2½ in a six-game match in New York.
- **2012**: A deep convolutional network, AlexNet, won the ImageNet image-recognition competition by a wide margin. This is usually taken as the start of the deep learning era.
- **2016**: DeepMind's AlphaGo beat Lee Sedol, one of the strongest Go players, 4 to 1 in Seoul.
- **2017**: The paper "Attention Is All You Need" introduced the **transformer**, the architecture behind modern language models.
- **2020**: OpenAI's GPT-3 showed that a very large language model could do many tasks from a few examples in its prompt.
- **30 November 2022**: ChatGPT was released and brought large language models (LLMs) to the general public.
- **2023 onwards**: Many "open-weight" models appeared that anyone can download, including small ones that run on a phone. Alibaba's Qwen3 family (April 2025), on which Aidal is built, ranges from 0.6 billion to 235 billion parameters.

What changed after 2012? Three things arrived together: much more data, much faster hardware for neural-network arithmetic (graphics processors, GPUs), and better training methods.

## Two traditions: symbols and learning

AI research has two great traditions. Modern systems often mix them.

| | Symbolic AI ("good old-fashioned AI") | Learning-based AI (machine learning) |
|---|---|---|
| Knowledge comes from | People writing rules, facts and logic | Examples (data) |
| Typical tools | Logic, search, rule engines, knowledge graphs | Statistics, neural networks |
| Strengths | Transparent, exact, needs little data, can explain its steps | Handles messy input (images, speech, everyday language), improves with more data |
| Weaknesses | Brittle: fails on cases the rule-writers did not foresee; expensive to maintain | Needs a lot of data and computing; hard to explain; can be confidently wrong |
| Example | A tax calculator, a route planner, a chess engine's search | A spam filter trained on labelled emails, a language model |

**Symbolic AI** represents the world with symbols (like `parent(anna, ben)`) and explicit rules, such as "IF the engine does not turn over AND the lights are dim THEN suspect the battery." Its reasoning can be printed out and checked.

**Learning-based AI** writes few rules. A program with adjustable numbers (parameters) is shown many examples, and an algorithm tunes the numbers until the outputs match. A spam filter learns which word patterns appear in spam; nobody writes those rules by hand.

Today the two meet: a language model (learned) may call a calculator or search engine (symbolic) as a tool, and AlphaZero combined learned evaluation of positions with tree search. A rule of thumb: if the rules are known and must be exact (tax law, unit conversion), write them down; if the pattern is fuzzy and examples are plentiful (handwriting), learn it.

## Search: finding a path through possibilities

Many problems can be described as moving from a starting **state** to a **goal state** through a sequence of **actions**; together these form a **state space**. A route planner's states are road junctions; a puzzle's states are arrangements of pieces. Search algorithms explore this space.

- **Breadth-first search (BFS)** looks at all states one step away, then all two steps away, and so on. It finds the path with the fewest steps, but not necessarily the cheapest one if steps have different costs.
- **Depth-first search (DFS)** follows one path as far as it can before backing up. It uses little memory but can wander down long useless paths.
- **Uniform-cost search** always expands the state with the lowest total cost so far, written `g(n)`. It finds the cheapest path, but it explores in every direction equally.
- **A\*** (Hart, Nilsson and Raphael, 1968) adds a **heuristic** `h(n)`, an estimate of the remaining cost from state `n` to the goal. It expands the state with the smallest `f(n) = g(n) + h(n)`. If the heuristic never overestimates the true remaining cost (it is **admissible**), A* is guaranteed to find a cheapest path, and a good heuristic lets it ignore hopeless directions. Straight-line distance is a classic admissible heuristic for road maps, because no road is shorter than a straight line.

Games with an opponent use **adversarial search**: the **minimax** method looks a few moves ahead, assuming you pick your best move and the opponent then picks the move worst for you. Deep Blue combined such search with a hand-tuned evaluation of positions and fast special hardware.

The big difficulty is **combinatorial explosion**: with 10 actions per state, looking 10 steps ahead means up to 10^10 (ten billion) paths. Heuristics, pruning and learned guidance tame it.

## Planning: deciding what to do

**Planning** is search where states describe the world with facts and actions have **preconditions** (what must be true before) and **effects** (what becomes true or false after). The STRIPS language from the Shakey project (1971) describes actions this way, and most later planning languages build on it.

For example, a household robot making tea might have these actions:

| Action | Preconditions | Effects |
|---|---|---|
| `fill-kettle` | kettle is empty | kettle has water; kettle is not empty |
| `boil` | kettle has water | water is hot |
| `put-teabag` | cup is clean | teabag in cup |
| `pour` | water is hot; teabag in cup | tea is made |

A planner searches for a sequence of actions whose combined effects make the goal ("tea is made") true. It can search forward from the start or backward from the goal, asking which action would produce the goal and what that action needs in turn. Planning is used in logistics, space missions and robotics. Language-model "agents" that split a task into steps are a looser form of planning: flexible, but less reliable than classical planners, whose plans can be checked.

## Worked examples

**Example 1: BFS versus A\* on a small map.**

Towns S (start), A, B, C, D and G (goal) are linked by roads with these lengths: S–A 2, S–B 5, S–D 3, A–B 2, A–C 4, B–C 1, B–G 6, C–G 3. Each road is one-way, from the first town named to the second. D is a dead end. The heuristic (an estimate of distance to G) is h(S)=6, h(A)=5, h(B)=4, h(C)=3, h(D)=9, h(G)=0.

1. **BFS** finds the path with fewest roads: S → B → G (two roads). Its length is 5 + 6 = 11.
2. **True cheapest path.** Check the options: S→A→B→C→G costs 2+2+1+3 = 8; S→A→C→G costs 2+4+3 = 9; S→B→C→G costs 5+1+3 = 9; S→B→G costs 11. The cheapest is 8.
3. **Is the heuristic admissible?** The true cheapest remaining costs are S 8, A 6, B 4, C 3, G 0 (D cannot reach G at all). Every h value is at most the true value (6 ≤ 8, 5 ≤ 6, 4 ≤ 4, 3 ≤ 3), so yes.
4. **Uniform-cost search** expands states in order of g: S (0), A (2), D (3), B (4, reached through A), C (5), G (8). Six expansions, including the useless dead end D.
5. **A\*** expands in order of f = g + h: S (0+6=6), A (2+5=7), B (4+4=8), C (5+3=8), G (8+0=8). D has f = 3 + 9 = 12, which is more than 8, so A* never expands it. Five expansions, same optimal answer S→A→B→C→G with cost 8.

Lesson: BFS minimises steps, not cost; A* with an admissible heuristic finds the cheapest path while skipping hopeless states.

**Example 2: forward chaining in a tiny expert system.**

Rules:
- R1: IF animal has feathers THEN animal is a bird.
- R2: IF animal is a bird AND animal cannot fly AND animal swims THEN animal is a penguin.
- R3: IF animal is a bird AND animal can fly THEN animal may be migratory.

Known facts: has feathers, cannot fly, swims.

1. Look for a rule whose conditions are all known. R1 matches ("has feathers"). Add the fact "is a bird".
2. Look again. R2 now matches: bird, cannot fly, swims. Add "is a penguin".
3. R3 does not match, because "can fly" is false. No rule adds anything new, so stop.

Conclusion: penguin. The chain of rules R1 then R2 is the explanation, which the system can show to a user. Notice the brittleness: if nobody states "swims", the system concludes nothing, and a flightless swimming bird that is not a penguin (the Galápagos cormorant) would be misclassified. A learned classifier copes with fuzzier input but cannot show such a clean chain of reasons.

## Common mistakes

- Thinking AI began with ChatGPT. The field dates from the 1950s, and many current ideas (neural networks, search, planning) are decades old.
- Treating "passes a Turing-style conversation" as proof of understanding. ELIZA fooled people in the 1960s with simple tricks; fluent text is not the same as reliable reasoning.
- Assuming symbolic AI is obsolete. Route planners, compilers, schedulers and chess engines rely on search and logic every day, and language models often call such tools.
- Confusing "fewest steps" with "lowest cost". BFS minimises the number of actions; uniform-cost search and A* minimise total cost.
- Using a heuristic that overestimates. If h is not admissible, A* may return a path that is not the cheapest.

## Key terms

- **Artificial intelligence (AI)**: the study and building of systems that perform tasks we associate with intelligence, such as reasoning, learning and perceiving.
- **Agent**: a system that perceives its environment and acts on it to achieve goals.
- **Turing test**: Turing's 1950 imitation game, in which a judge tries to tell a machine from a person through typed conversation.
- **AI winter**: a period of reduced funding and interest after expectations were not met.
- **Expert system**: a program that encodes specialist knowledge as if-then rules and reasons with them.
- **Symbolic AI**: AI based on explicit symbols, rules and logic written by people.
- **Machine learning**: AI that improves its performance by learning parameters from data.
- **State space**: the set of all states a problem can be in, linked by actions.
- **Heuristic**: an estimate that guides search, such as straight-line distance to the goal.
- **Admissible heuristic**: a heuristic that never overestimates the true remaining cost.
- **A\* search**: search that expands the state with the smallest g(n) + h(n).
- **Planning**: finding a sequence of actions, each with preconditions and effects, that reaches a goal.

## Check yourself

1. Why did Turing replace the question "Can machines think?" with the imitation game?
Answer: Because "think" is vague and hard to test; the imitation game gives a concrete, observable test based on behaviour.

2. Which event is usually treated as the founding of AI as a field, and when was it?
Answer: The Dartmouth summer research project of 1956, proposed in 1955 by McCarthy, Minsky, Rochester and Shannon.

3. Give one cause of the first AI winter.
Answer: Promises were not met; for example, the 1973 Lighthill report in the UK judged progress disappointing, and from 1974 US and UK funders cut undirected AI research.

4. Name one strength of symbolic AI and one strength of learning-based AI.
Answer: Symbolic AI is transparent and exact and needs little data; learning-based AI handles messy, fuzzy input such as images and everyday language and improves with more data.

5. In Example 1, why did BFS return a more expensive path than A*?
Answer: BFS minimises the number of roads, not their total length; S→B→G has only two roads but costs 11, while the cheapest path has four roads and costs 8.

6. What does it mean for a heuristic to be admissible, and why does it matter for A*?
Answer: It never overestimates the true remaining cost; with an admissible heuristic A* is guaranteed to find a cheapest path.

7. In STRIPS-style planning, what are preconditions and effects?
Answer: Preconditions are facts that must be true before an action can be taken; effects are the facts the action makes true or false.

## Sources and further reading

- [Poole and Mackworth, Artificial Intelligence: Foundations of Computational Agents, 3e](https://artint.info): chapters on agents, search (including A*) and planning with STRIPS-style actions.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "History of artificial intelligence", "Dartmouth workshop", "AI winter" and "A* search algorithm" for dates and further references.
- [MIT OpenCourseWare](https://ocw.mit.edu): the course 6.034 Artificial Intelligence has lectures on search, rule-based systems and the history of the field.
- [Dive into Deep Learning](https://d2l.ai): the introduction chapter explains why deep learning took off after 2012.
- [arXiv preprints](https://arxiv.org): "Attention Is All You Need" (Vaswani and others, 2017) introduced the transformer.
