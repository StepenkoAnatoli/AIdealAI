---
title: Cognitive Science and Models of the Mind
subject: 0313/cognitive-psychology
order: 2
levels: [7, 8]
sources: [wikipedia-en, arxiv, d2l]
further_reading: [sep]
---
# Cognitive Science and Models of the Mind

The first lesson in this subject described what people do when they attend, remember and reason. This lesson asks how we explain it. Cognitive science builds explicit models of the mind that can be run, fitted to data and compared. We cover the main families of model (symbolic, connectionist, Bayesian and predictive processing), dual-process theories and their critics, the meeting of cognitive science with AI and language models, and open research problems. No family wins outright; each answers some questions well and others badly.

## Levels of explanation and what a model is for

David Marr's book *Vision* (1982) gave the field a vocabulary it still uses. He separated three levels at which an information-processing system can be understood:

| Level | Question | Example for depth perception |
|---|---|---|
| Computational | What problem is solved, and why is this the right solution? | Recover the 3D layout of a scene from two slightly different 2D images |
| Algorithmic (representational) | What representations and steps carry it out? | Match features between the two eyes' images and compute disparity |
| Implementational | How is it physically realised? | Binocular neurons in visual cortex |

Many debates are really about which level a theory lives at. A Bayesian model is usually a computational-level claim; a connectionist network is usually an algorithmic one. "The brain is not doing Bayes' rule, it is just neurons" confuses what is computed with how.

A model here is a mechanism that produces behaviour, not a verbal summary. Good models make quantitative predictions (reaction-time distributions, error patterns, learning curves) that could have turned out wrong. Researchers compare candidate models on the same trial-by-trial data, asking which predicts held-out data best while penalising flexibility (cross-validation, or criteria such as AIC and BIC).

## Symbolic models: thought as rule-governed symbol manipulation

The classical view grew out of early computer science. In their 1975 Turing Award lecture, published in 1976, Allen Newell and Herbert Simon stated the **physical symbol system hypothesis**: a system that stores and manipulates symbols according to rules has the necessary and sufficient means for general intelligent action. Thinking, on this view, is like running a program over structured representations.

Two properties made the view attractive:

- **Productivity**: a finite set of rules can generate unlimited new thoughts and sentences.
- **Systematicity**: anyone who can think "John loves Mary" can think "Mary loves John", because both are built from the same parts by the same rule.

Symbolic work led to **cognitive architectures**, unified programs that model many tasks with one fixed set of mechanisms, as Newell urged in *Unified Theories of Cognition* (1990). The best known are Soar (Laird, Newell and Rosenbloom, 1987) and John Anderson's ACT-R (integrated overview in *Psychological Review*, 2004). ACT-R combines production rules ("if the goal is X and the buffer holds Y, then do Z") with a declarative memory whose retrieval speed depends on how recently and often an item was used, so it predicts reaction times.

Criticisms include brittleness on messy input, difficulty learning rules from raw data, and the **symbol grounding problem** (Stevan Harnad, 1990): how do symbols get meaning, rather than only pointing to other symbols like a dictionary?

## Connectionism: knowledge in the weights

Connectionist or **parallel distributed processing (PDP)** models, brought to wide attention by the two-volume *Parallel Distributed Processing* (Rumelhart, McClelland and the PDP Research Group, 1986), represent knowledge as patterns of connection strengths among many simple units. Learning adjusts the weights, usually by error-driven rules such as backpropagation. There are no explicit rules; rule-like behaviour emerges.

A famous test case was the English past tense. Rumelhart and McClelland (1986) trained a network that learned regular and irregular verbs together and showed something like children's U-shaped development ("went", then "goed", then "went" again). Steven Pinker and Alan Prince (1988) argued that it missed the special status of the regular rule and that some of its success came from how the training set was arranged. The "past-tense debate" became a template for arguing about rules versus associations.

Also in 1988, Jerry Fodor and Zenon Pylyshyn argued in *Cognition* that connectionism either fails to explain systematicity or merely implements a symbolic system. Paul Smolensky replied that symbols could be approximate descriptions of sub-symbolic processing. Jeffrey Elman (1990) showed that a recurrent network trained only to predict the next word developed internal representations grouping words by grammatical category, an early ancestor of today's language models.

Connectionism's strengths are graceful degradation, learning from data and similarity-based generalisation; its classic weaknesses are opacity, data hunger and weak generalisation beyond the training distribution. Modern deep learning is connectionism at enormous scale, and the systematicity argument has returned, as we will see.

## Bayesian models: cognition as inference under uncertainty

Bayesian models start from the computational level. The world is uncertain and the senses are noisy, so the mind should combine **prior** knowledge with the **likelihood** of the evidence to reach a **posterior** belief:

`P(hypothesis | data) is proportional to P(data | hypothesis) x P(hypothesis)`

Landmark results include:

- **Cue combination.** Marc Ernst and Martin Banks (2002, *Nature*) showed that when people judge an object's size by both sight and touch, they weight each cue in inverse proportion to its noise, close to the statistically optimal weighting (see the worked example).
- **Motion illusions.** Yair Weiss, Eero Simoncelli and Edward Adelson (2002) explained several motion illusions as the output of an optimal observer with a prior favouring slow speeds.
- **Everyday predictions.** Thomas Griffiths and Joshua Tenenbaum (2006) found that people's predictions of quantities such as a man's total lifespan, given his current age, closely matched real-world distributions.
- **Learning structure.** Tenenbaum, Kemp, Griffiths and Goodman's 2011 *Science* review "How to grow a mind" argued that hierarchical Bayesian models over structured representations (graphs, grammars, programs) can explain how children learn so much from so little data.

Critics are strong and worth reading in full. Matt Jones and Bradley Love (2011, *Behavioral and Brain Sciences*) warned against "Bayesian fundamentalism", modelling that tells us little about mechanisms, and urged links to the algorithmic level. Jeffrey Bowers and Colin Davis (2012) called many accounts "just-so stories": with freedom to choose priors, likelihoods and the hypothesis space after seeing the data, almost any behaviour can be made to look optimal. A response from within the field is **resource-rational analysis** (Falk Lieder and Thomas Griffiths, 2020): assume people make the best use of *limited* computation, so that heuristics and biases become predictable consequences of costly thinking rather than failures.

## Predictive processing and the free-energy principle

Predictive processing proposes that the brain constantly generates top-down predictions of its own sensory input and passes upwards mainly the **prediction errors**, the parts that were not predicted. Rajesh Rao and Dana Ballard (1999) showed that a hierarchical predictive coding network trained on natural images reproduced some puzzling properties of visual neurons. Karl Friston generalised the idea into the **free-energy principle** (an influential 2010 review in *Nature Reviews Neuroscience*): living systems act to minimise a quantity that bounds surprise, either by updating their models (perception) or by changing the world to fit their predictions (**active inference**). Andy Clark's 2013 *Behavioral and Brain Sciences* target article and Jakob Hohwy's *The Predictive Mind* (2013) brought the framework to philosophy and psychology.

Supporters value its reach: one principle for perception, action and attention (the weighting of prediction errors by their expected reliability). Critics answer that the free-energy principle in its general form may be unfalsifiable, a mathematical framework rather than an empirical theory; that specific neural claims, such as distinct prediction and error neurons, have mixed evidence; and that it is not always clear what it adds to Bayesian models. Separate the general framework from the specific, testable models built within it.

## Dual-process theories and their critics

The first lesson introduced the popular "System 1 and System 2" picture. In research, **dual-process theories** claim that reasoning and judgement draw on two qualitatively different types of processing. Jonathan Evans and Keith Stanovich (2013) defined the core distinction as **Type 1** processes that do not require working memory and **Type 2** processes that do, treating features such as "fast", "unconscious" or "biased" as typical correlates rather than defining properties.

A standard tool is Shane Frederick's (2005) **Cognitive Reflection Test**, whose items invite an intuitive wrong answer that reflection can override (see worked example 2).

Critics argue the distinction is less clean than it looks:

- Arie Kruglanski and Gerd Gigerenzer (2011) argued that intuitive and deliberate judgements both follow rules and can be explained by a single set of principles.
- David Melnikoff and John Bargh (2018) argued that the features said to cluster together (unconscious, uncontrollable, effortless, fast) often come apart in real data, so there is no natural "number two".
- Wim De Neys (2023, *Behavioral and Brain Sciences*) argued against the **exclusivity** assumption: evidence suggests intuition can itself produce the "logical" answer, and people often detect conflict between intuitive and logical answers without deliberating. He proposed a revised architecture in which several intuitions compete and deliberation is triggered by how uncertain that competition leaves us.

The debate now centres on mechanisms: what triggers deliberation, how conflict is detected, and whether "two" is a useful number or a convenient simplification.

## Cognitive science, AI and language models

Cognitive science and AI began as one project, and they are converging again.

- **Models of the brain.** Deep networks trained to recognise objects turned out to predict responses of neurons in the primate visual stream better than earlier hand-built models (Yamins, DiCarlo and colleagues, 2014). For language, Martin Schrimpf and colleagues (2021, *PNAS*) reported that transformer language models predicted fMRI and other neural responses to sentences, and that models better at next-word prediction tended to predict brain activity better.
- **Psychology of models.** Marcel Binz and Eric Schulz (2023, *PNAS*) gave GPT-3 classic cognitive tasks. It did well on many decision vignettes and a bandit task, but small changes to vignettes could lead it far astray, it showed no sign of directed exploration, and it failed badly at causal reasoning.
- **Models of behaviour.** In 2025 Binz and colleagues reported in *Nature* a model called Centaur, a large language model fine-tuned on Psych-101, a dataset of trial-by-trial data from 160 experiments with about 60,000 participants. It predicted held-out participants better than many domain-specific cognitive models. A critique by Nai Ding and Wei Liu (2026) found evidence that it had learned shortcuts in the data rather than the tasks, which shows that predictive accuracy is not the same as explanation.
- **Language versus thought.** Kyle Mahowald, Anna Ivanova and colleagues (2024, *Trends in Cognitive Sciences*) distinguished **formal linguistic competence** (knowing the rules and patterns of a language), at which modern models excel, from **functional competence** (using language to reason, plan and model the world), at which they are much less reliable. They tie this to brain evidence that the human language network is separate from networks for reasoning.
- **Systematicity returns.** Brenden Lake and Marco Baroni (2023, *Nature*) showed that a standard transformer trained by meta-learning on many small compositional tasks could generalise systematically to new combinations about as well as people, a direct reply to Fodor and Pylyshyn. Lake, Ullman, Tenenbaum and Gershman (2017, *Behavioral and Brain Sciences*) set out what human-like learning should add: causal models, intuitive physics and psychology, and learning from few examples.

Two warnings apply. Models may have seen published test items in training (**data contamination**), so classic tasks need new variants. And similar outputs do not imply similar mechanisms.

## Open problems and doing research

Questions that remain open, and that doctoral projects regularly tackle:

1. **Compositional generalisation.** What inductive biases let people recombine known parts so reliably, and can learning systems acquire them from realistic amounts of data?
2. **Grounding.** Does meaning require perception and action, or can it emerge from text statistics, and how could we tell?
3. **Bridging levels.** How do Bayesian or predictive theories map onto algorithms real neurons could run?
4. **Individual differences.** Most models describe an average participant; hierarchical models of how people differ are harder to fit.
5. **Theory versus prediction.** If an opaque model predicts behaviour best, what counts as understanding?

Typical methods are computational modelling and model comparison, large online experiments, eye-tracking, neural data and reanalysis of open datasets. A good way to find a question: take two models that both claim to explain a phenomenon, find a condition where they predict different behaviour, and run a preregistered experiment that tells them apart.

## Worked examples

**Example 1: optimal cue combination.** A participant judges the height of a ridge. Vision alone gives an estimate of 50 mm with noise standard deviation 2 mm; touch alone gives 55 mm with standard deviation 4 mm.

1. Variances: vision 2² = 4; touch 4² = 16.
2. Reliability is 1/variance: vision 0.25, touch 0.0625. Sum = 0.3125.
3. Weights: vision 0.25 / 0.3125 = 0.8; touch 0.0625 / 0.3125 = 0.2.
4. Combined estimate: 0.8 x 50 + 0.2 x 55 = 40 + 11 = 51 mm.
5. Combined variance: 1 / 0.3125 = 3.2, standard deviation about 1.79 mm, smaller than either cue alone.
6. The test: if visual noise is increased experimentally, the weight on touch should rise in the predicted amount. Ernst and Banks found this pattern.

**Example 2: the bat and the ball.** "A bat and a ball cost 1.10 in total. The bat costs 1.00 more than the ball. How much is the ball?"

1. Intuitive answer: 0.10. Check: the bat would be 1.10 and the total 1.20, so it is wrong.
2. Let the ball cost x. The bat costs x + 1.00. Then x + (x + 1.00) = 1.10, so 2x = 0.10 and x = 0.05.
3. A dual-process reading says Type 1 offers 0.10 and Type 2 must override it. De Neys's critique asks a design question: do people who answer 0.10 show signs of noticing the conflict (slower responses, lower confidence) compared with versions of the item without a misleading intuition? If yes, the "logical" check is partly intuitive too.

**Example 3: evaluating a model claim.** A paper reports that a language model's answers correlate highly with human answers on 20 classic reasoning problems. Ask: (1) were the problems or their answers likely in the training data? (2) do the model and people share *errors*, or only correct answers any competent solver would give? (3) does agreement survive changes of surface wording? (4) would a simple heuristic baseline correlate just as well?

## Common mistakes

- Treating a computational-level (for example Bayesian) theory as a claim that neurons literally calculate Bayes' rule.
- Saying connectionism "has no representations"; it has distributed ones.
- Treating Type 1 and Type 2 as separate brain systems, or defining them by speed alone.
- Concluding that a model which predicts behaviour well has explained it.
- Ignoring model flexibility: a model that can fit any result predicts nothing.

## Key terms

- **Marr's levels**: computational, algorithmic and implementational levels of explanation.
- **Cognitive architecture**: a fixed, unified set of mechanisms used to model many tasks, such as ACT-R or Soar.
- **Systematicity**: the ability to think one thought implies the ability to think structurally related thoughts.
- **Connectionism (PDP)**: modelling cognition with networks of simple units whose weights store knowledge.
- **Resource rationality**: optimal use of limited cognitive resources.
- **Prediction error**: the difference between predicted and actual input.
- **Type 1 and Type 2 processing**: processing that does not, or does, require working memory.
- **Formal versus functional linguistic competence**: knowing language patterns versus using language to think.
- **Data contamination**: test items appearing in a model's training data.

## Check yourself

1. At which of Marr's levels does an ideal-observer Bayesian model usually sit, and why does this matter for criticism?
Answer: The computational level; criticism that the brain cannot run exact Bayesian computation targets the algorithmic level and does not refute the computational claim, though it does demand an algorithmic account.

2. What was Fodor and Pylyshyn's dilemma for connectionism?
Answer: Either connectionist networks fail to explain systematicity, or they explain it only by implementing a classical symbol system, in which case they are not a new theory of cognition.

3. In worked example 1, what would the combined estimate be if both cues had standard deviation 3 mm?
Answer: The weights would be equal (0.5 each), so the estimate would be 52.5 mm.

4. State the main "just-so story" criticism of Bayesian models.
Answer: Because priors, likelihoods and hypothesis spaces can be chosen after seeing the data, almost any behaviour can be made to look optimal, so the models risk being unfalsifiable.

5. How do Evans and Stanovich define Type 2 processing?
Answer: As processing that requires working memory; speed, consciousness and accuracy are typical correlates, not defining features.

6. What is the exclusivity assumption that De Neys criticises?
Answer: The assumption that intuitive and deliberate processing produce different, unique responses, so that the logically correct answer can only come from deliberation.

7. Give two reasons to be cautious when a language model passes a classic cognitive test.
Answer: The test or its answers may have been in the training data, and matching outputs do not show matching mechanisms; new variants and error-pattern comparisons are needed.

## Sources and further reading

- [English Wikipedia](https://en.wikipedia.org): articles on David Marr, connectionism, the physical symbol system hypothesis, ACT-R, Bayesian approaches to brain function, predictive coding, the free energy principle and dual process theory, with references to the original papers.
- [Stanford Encyclopedia of Philosophy](https://plato.stanford.edu): entries "Connectionism", "The Computational Theory of Mind" and "Cognitive Science" give careful accounts of the systematicity and grounding debates.
- [arXiv preprints](https://arxiv.org): open versions of "Using cognitive psychology to understand GPT-3" (Binz and Schulz), "Dissociating language and thought in large language models" (Mahowald and colleagues) and "A foundation model to predict and capture human cognition" (Binz and colleagues).
- [Dive into Deep Learning](https://d2l.ai): the modern neural network methods that descend from connectionism, with runnable code.
