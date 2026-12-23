---
title: Computational humour
subject: 0232/humour-and-comedy
order: 7
levels: [7, 8]
sources: [wikipedia-en, d2l]
further_reading: [udl, arxiv]
---
# Computational humour

Computational humour asks whether machines can recognise, explain and produce humour, and what building such systems teaches us about humour itself. The field began with rule-based riddle generators, moved to statistical classifiers and shared tasks, and now has to make sense of large language models (LLMs) that produce fluent jokes on demand while failing in revealing ways. Assuming lessons 5 and 6, this lesson surveys landmark systems and datasets, what LLMs do with humour, why evaluation is the hardest part, and which problems are open.

## Rule-based joke generators

The first working generators chose narrow, well-defined joke types where the "logical mechanism" could be written down as rules.

**JAPE.** Kim Binsted and Graeme Ritchie described JAPE (Joke Analysis and Production Engine) in 1994 ("An implemented model of punning riddles", with a companion paper "A symbolic description of punning riddles and its computer implementation"). JAPE generated question-and-answer punning riddles from an ordinary lexicon that contained no humour-specific information. It separated two kinds of structure:

- **Schemata** describe how the key words of a riddle relate: for example, a compound word is split into two parts, and each part is replaced by a word or phrase that means the same thing.
- **Templates** turn the result into surface text, such as "What do you call a ... ?" or "What do you get when you cross ... ?".

A riddle of the kind JAPE built (written for this lesson): "What do you call a horse that only goes out after dark? A night mare." The schema decomposes *nightmare* into *night* and *mare*, finds a description for each (*after dark*, *a horse*), and the template assembles the question. The joke is guaranteed to have a well-formed pun, because the program built it from the lexicon. JAPE's outputs were recognisably jokes, but many were weak, and the authors proposed adding ranking heuristics.

**STANDUP.** Ritchie, Ruli Manurung, Helen Pain, Annalu Waller, Rolf Black and Dave O'Mara rebuilt JAPE's mechanisms into STANDUP (reported in 2007), an interactive "language playground" for children with complex communication needs, such as children with cerebral palsy who use communication aids. Children could ask for a joke on a topic or containing a word. An evaluation with nine pupils aged 8 to 13 at a special school was encouraging. It shows that computational humour can serve a humane purpose: joke-telling is a social skill these children had few ways to practise.

**Other early systems.** Lessard and Levison generated Tom Swifties (adverb puns) in 1992, and Oliviero Stock and Carlo Strapparava's HAHAcronym (early 2000s) produced humorous reinterpretations of acronyms.

Rule-based systems are transparent, controllable and safe, but each covers one narrow form, needs hand-built resources, and cannot tell a clever pun from a flat one.

## Statistical generation

A second wave replaced hand-written rules with statistics over large corpora.

Saša Petrović and David Matthews (2013, "Unsupervised joke generation from big data") generated jokes in the template "I like my X like I like my Y, Z", for example (an original instance) "I like my tea like I like my opinions: strong." Using Google 2-gram counts and WordNet, their model encoded four assumptions: the attribute Z should co-occur with both nouns, rarer attributes are funnier, attributes with more senses are funnier (the pun needs two senses of *strong*), and the two nouns should be dissimilar. In human ratings, 16.3% of the best model's jokes were judged funny, against 33.1% of human-written jokes in the same template from Twitter and 3.7% for a baseline.

Khalid Alnajjar and Mika Hämäläinen ("When a Computer Cracks a Joke: Automated Generation of Humorous Headlines") replaced one word in news headlines, scoring candidates for sound similarity to the original word, concreteness, surprise and negative relation to a target. Raters judged 36% of the system's headlines at least slightly funny, against 56% of human-edited ones.

Robert West and Eric Horvitz (2019, "Reverse-Engineering Satire, or 'Paper on Computational Humor Accepted Despite Making Serious Advances'") reversed the problem. In an online game, Unfun.me, players edited satirical headlines from *The Onion* as little as possible to make them sound like real news, and other players rated the results. The 2,801 edited versions of 1,191 headlines showed that the humour usually sits in one or two words, typically in a noun phrase near the end of the headline (a "micro-punchline"); that single-word substitutions involved a small set of script oppositions, dominated by high versus low stature; and that the commonest logical mechanism was false analogy. This is a fine example of a computational study testing linguistic theory (lesson 5).

## Humour detection: datasets and shared tasks

Detection treats humour as a classification or regression problem: is this text funny, how funny, and where is the joke?

**Early classifiers.** Rada Mihalcea and Carlo Strapparava (2005, "Making Computers Laugh") collected about 16,000 one-liners from the web and contrasted them with non-humorous sentences: Reuters news titles, proverbs, and British National Corpus sentences. Stylistic features (alliteration and rhyme, antonymy, adult slang) plus content features reached accuracies from about 79% (against BNC sentences) to about 97% (against news titles).

The spread between those figures is the key lesson. When jokes and non-jokes come from different sources, a classifier can learn source differences (length, style, topic) instead of humour. Later datasets built from different sources with different lengths and punctuation raise the same worry, and high accuracy on them should be read with suspicion until tested on harder negatives.

**Shared tasks.** The SemEval evaluation series has run several humour tasks:

| Task | Organisers | What systems had to do | Data and scale |
|---|---|---|---|
| SemEval-2017 Task 7: Detection and Interpretation of English Puns | Tristan Miller, Christian Hempelmann, Iryna Gurevych | Decide if a context contains a pun, find the pun word, and identify its two senses | 4,030 contexts: 2,250 homographic and 1,780 heterographic; 10 teams |
| SemEval-2020 Task 7: Assessing Humor in Edited News Headlines | Nabil Hossain, John Krumm, Michael Gamon, Henry Kautz | Predict the funniness (0 to 3) of a headline with one word changed, and pick the funnier of two edits | Crowd-rated micro-edits (the Humicroedit data); 48 and 31 teams |
| SemEval-2021 Task 7: HaHackathon, Detecting and Rating Humor and Offense | J. A. Meaney, Steven Wilson, Luis Chiruzzo, Adam Lopez, Walid Magdy | Detect humour, rate humour and offence, and predict whether raters disagree | 10,000 texts, each rated by 20 annotators aged 18 to 70 |

Two design ideas from these tasks are now standard. **Minimal pairs** (an original headline and an edited one, or a satirical headline and its "unfunned" twin) hold everything constant except the humour, which defeats source artefacts. **Disagreement as a target**, as in HaHackathon's controversy subtask, treats the fact that people differ about humour as data rather than noise.

Zachary Horvitz and colleagues (2024, "Getting Serious about Humor: Crafting Humor Datasets with Unfunny Large Language Models") showed that LLMs are good at the reverse job of removing humour from a joke with minimal edits. Such "unfunned" texts can serve as hard negatives for training and testing detectors, including in an English-Hindi code-mixed setting.

## What large language models do with jokes

LLMs are trained on vast amounts of text that includes jokes, explanations of jokes and discussions of humour. The Transformer architecture behind them, and how such models are trained, is covered in the deep-learning textbooks listed below. Several studies give a mixed picture.

- **Repetition.** Sophie Jentzsch and Kristian Kersting (2023, "ChatGPT is fun, but it is not funny! Humor is still challenging Large Language Models") asked ChatGPT for jokes 1,008 times; over 90% of the outputs were the same 25 jokes. The model could explain many genuine jokes correctly but also produced confident explanations for texts that were not funny, and features typical of jokes could make it misclassify non-jokes.
- **Understanding.** Jack Hessel, Lillian Lee, Yejin Choi and colleagues (2023, "Do Androids Laugh at Electric Sheep? Humor 'Understanding' Benchmarks from The New Yorker Caption Contest") set three tasks: match a caption to its cartoon, pick the better caption, and explain why a caption is funny. The best multimodal models were about 30 accuracy points behind humans on matching, and human-written explanations were preferred to few-shot GPT-4's in more than two-thirds of comparisons, even when the model was given a human description of the cartoon.
- **Rated funniness.** Drew Gorenz and Norbert Schwarz (2024, *PLOS ONE*) found that lay raters judged ChatGPT 3.5's responses to three short joke-writing prompts funnier on average than those of most lay participants, and rated its satirical headlines about as funny as real ones from *The Onion*. The authors note limits: one model, constrained prompts with examples, text only, and a student sample for the headlines.
- **Professional use.** Piotr Mirowski and colleagues (2024, "A Robot Walks into a Bar: Can Language Models Serve as Creativity Support Tools for Comedy? An Evaluation of LLMs' Humour Alignment with Comedians") ran workshops with 20 professional comedians. Most found the models of limited use as writing partners: the material felt generic and dated, and they felt that safety filtering flattened edgier or minority perspectives.

**Where LLMs fail, and why it is interesting.**

1. **Memorised versus generated.** Fluent output may be a familiar joke reproduced rather than a new one composed. Claims of creativity need checks against known joke collections.
2. **Explanation without understanding.** A plausible explanation can be produced for a non-joke, so explanation quality is not proof that the model detected the incongruity.
3. **Sound-based puns.** Models read text split into subword tokens, so sound similarity is not directly visible; researchers have proposed this as one reason heterographic puns and rhymes can be harder. This is a hypothesis to test, not a settled finding.
4. **Averaging towards the bland.** A model that predicts likely continuations, then is tuned to be agreeable and safe, tends towards the most typical joke, while humour depends on the unexpected.
5. **No audience model.** Humour depends on who is listening, what they know and the mood (lesson 3). A model without that context can produce a well-formed joke at the wrong moment.

## Evaluating humour

Evaluation is the field's hardest methodological problem, because funniness exists only in a reader's response, and readers differ.

- **Rating scales** (such as 0 to 3 or 1 to 7) are easy to collect but noisy. Raters use scales differently, and the same joke is rated differently by people of different ages, cultures and tastes.
- **Pairwise comparison** (which of two is funnier?) is usually more reliable than absolute ratings and supports ranking models, but it hides how funny either item is.
- **Agreement** should always be reported. Low agreement may mean a poor task design, or it may reflect genuine disagreement about humour, which is why HaHackathon modelled it directly.
- **Automatic overlap metrics** against reference jokes are close to useless: a joke can succeed in many ways and fail by one word.
- **LLMs as judges** are cheap but inherit the models' biases, for example towards familiar joke forms, and must be validated against human judgements.
- **Contamination**: famous jokes and benchmark items may be in a model's training data, so a test of "understanding" can become a test of memory.
- **Offence and harm** must be evaluated alongside funniness: a system that becomes funnier by becoming crueller has not improved.

## Open problems and research practice

Open questions include:

- **Theory-guided generation and analysis**: can the script oppositions and logical mechanisms of GTVH be detected or controlled in neural models, and would doing so improve quality or explanation?
- **Beyond English and beyond text**: multilingual and cross-cultural humour, code-mixing, and multimodal humour (cartoons, video, timing and delivery).
- **Personalisation and context**: modelling who finds what funny, and when humour is welcome, without stereotyping users.
- **Faithful explanation**: testing whether an explanation reflects what the model actually used.
- **Measuring novelty**: separating genuine composition from recombination of memorised material.
- **Safety and fairness**: avoiding jokes that target groups or cause harm, without erasing satire, self-deprecation and minority voices.

A doctoral project in this area typically combines three things: a precise question grounded in humour theory, a carefully built dataset (often of minimal pairs, with documented sources and licences), and a well-designed human evaluation with stated sample sizes, rater instructions, agreement statistics and, ideally, a preregistered analysis. Good questions often come from a confound in an existing benchmark, or from the SemEval task papers' analyses of system errors.

## Worked examples

**Example 1: reading the Petrović and Matthews results.**

1. Human jokes: 33.1% rated funny. Best model: 16.3%. Baseline: 3.7%.
2. Model relative to humans: 16.3 ÷ 33.1 = 0.49, so the model reached about half the human rate.
3. Model relative to baseline: 16.3 ÷ 3.7 = 4.4, so its modelling choices made jokes over four times as likely to be judged funny.
4. Note the ceiling: even human jokes in this template were judged funny only a third of the time. Percentages are only meaningful relative to a human benchmark in the same format.

**Example 2: diagnosing a dataset artefact.** A student reports 97% accuracy separating jokes from news titles.

1. Ask how the negatives differ from the positives apart from humour: news titles are short, capitalised, formal and about current events.
2. Test a trivial baseline using only length, capitalisation and punctuation. If it scores highly, the classifier may be using form, not humour.
3. Build minimal pairs: for each joke, an edited version with the humour removed and everything else as close as possible (by hand, or with an LLM followed by human checking).
4. Retrain and test on the pairs. The drop in accuracy measures how much of the original result was artefact.

**Example 3: is a preference significant?** In a pairwise evaluation, raters prefer system A's joke over system B's in 60 of 100 independent pairs. Is A better?

1. Null hypothesis: each preference is a fair coin, p = 0.5.
2. Normal approximation: mean 50, standard deviation √(100 × 0.5 × 0.5) = 5, so z = (60 − 50) ÷ 5 = 2.0, two-sided p about 0.046.
3. Exact binomial test: P(X ≥ 60) = 0.028, so two-sided p = 0.057.
4. The two methods fall on opposite sides of 0.05, so this is borderline evidence. Collect more pairs, and check that pairs are independent (not the same rater or prompt repeated).

## Common mistakes

- Taking high detection accuracy at face value without checking how negatives were chosen.
- Treating a fluent explanation of a joke as proof of understanding.
- Counting a reproduced classic joke as generated humour.
- Reporting average ratings without rater agreement, sample size or comparison with human-written jokes in the same format.
- Optimising funniness while ignoring offence, or removing all edge in the name of safety without measuring what is lost.

## Key terms

- **Computational humour**: the study and engineering of systems that recognise, explain or generate humour.
- **Schema and template (JAPE)**: a schema relates a riddle's key words; a template turns them into surface text.
- **Shared task**: a competition in which many teams tackle one task on common data with a common evaluation.
- **Homographic and heterographic puns**: puns whose two meanings share a spelling, or rely on different spellings with similar sounds.
- **Minimal pair**: two texts that differ only in the feature of interest, such as a funny headline and its unfunned version.
- **Dataset artefact**: a superficial difference between classes that a model can exploit instead of the intended property.
- **Contamination**: overlap between test items and a model's training data.

## Check yourself

1. What separated JAPE's schemata from its templates?
Answer: Schemata define the relationships between a riddle's key words (such as splitting a compound and finding synonyms); templates produce the surface wording of the question and answer.

2. Why did Mihalcea and Strapparava's accuracy vary from about 79% to 97%?
Answer: It depended on which non-humorous texts were used as negatives; news titles differ from one-liners in many ways besides humour, so they were easier to separate.

3. Name the three subtasks of SemEval-2017 Task 7.
Answer: Pun detection, pun location and pun interpretation.

4. What did West and Horvitz's Unfun.me data suggest about where humour sits in satirical headlines?
Answer: Usually in one or two words, often in a noun phrase near the end, forming a micro-punchline.

5. What was striking about the jokes ChatGPT produced in Jentzsch and Kersting's study?
Answer: Over 90% of 1,008 outputs were repetitions of the same 25 jokes.

6. Why is HaHackathon's controversy subtask methodologically interesting?
Answer: It treats disagreement between raters as a property to predict rather than as noise.

7. Give two reasons why LLM judges must be checked against human ratings.
Answer: They may share biases such as preferring familiar joke forms, and they may have seen the test jokes in training (contamination).

8. In a pairwise test, raters prefer system A in 58 of 100 pairs. Using the normal approximation, what is z?
Answer: (58 − 50) ÷ 5 = 1.6, which is not significant at the 0.05 level.

## Sources and further reading

- [arXiv preprints](https://arxiv.org): open papers by title: "An implemented model of punning riddles" and "A symbolic description of punning riddles and its computer implementation" (Binsted and Ritchie); "Reverse-Engineering Satire, or 'Paper on Computational Humor Accepted Despite Making Serious Advances'" (West and Horvitz); "SemEval-2020 Task 7: Assessing Humor in Edited News Headlines" (Hossain and colleagues); "When a Computer Cracks a Joke: Automated Generation of Humorous Headlines" (Alnajjar and Hämäläinen); "Do Androids Laugh at Electric Sheep? Humor 'Understanding' Benchmarks from The New Yorker Caption Contest" (Hessel and colleagues); "ChatGPT is fun, but it is not funny! Humor is still challenging Large Language Models" (Jentzsch and Kersting); "Getting Serious about Humor: Crafting Humor Datasets with Unfunny Large Language Models" (Horvitz and colleagues); "A Robot Walks into a Bar: Can Language Models Serve as Creativity Support Tools for Comedy?" (Mirowski and colleagues).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Computational humor", "SemEval" and "Tom Swifty".
- [Dive into Deep Learning](https://d2l.ai): chapters on attention, Transformers and pretrained language models, for how the models discussed here work.
- [Simon Prince, Understanding Deep Learning](https://udlbook.github.io/udlbook/): the chapters on transformers and on measuring performance, for a careful treatment of model training and testing.
