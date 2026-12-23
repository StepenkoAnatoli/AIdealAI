---
title: The linguistics of humour
subject: 0232/humour-and-comedy
order: 5
levels: [6, 7]
sources: [wikipedia-en, wiktionary]
further_reading: [sep, universal-dependencies, arxiv]
---
# The linguistics of humour

Lesson 1 described incongruity loosely: a joke sets up one reading and forces another. Linguists have made that idea precise enough to test, to compare jokes and to program. This lesson covers Victor Raskin's Semantic Script Theory of Humour and the General Theory of Verbal Humour he built with Salvatore Attardo, then where the "second reading" comes from in sounds, word parts and sentence structure, pragmatics and irony through Paul Grice's maxims, and the translation of humour. All examples are original.

## Scripts and the Semantic Script Theory of Humour

In *Semantic Mechanisms of Humor* (Dordrecht: Reidel, 1985), Victor Raskin proposed a theory of jokes based on **scripts**. A script is a structured bundle of knowledge that a word or situation calls up: DOCTOR brings with it patients, examinations, a surgery and appointments; RESTAURANT brings menus, waiters, ordering and paying.

The **Semantic Script Theory of Humour (SSTH)** states that a text is a joke if two conditions hold:

1. **Overlap**: the text is compatible, fully or in part, with two different scripts.
2. **Opposition**: the two scripts are opposed in a special sense.

The point where the hearer is forced to switch from the first script to the second is the **script-switch trigger**, usually an ambiguous word or a contradiction placed near the end.

Raskin grouped oppositions at a very abstract level into three kinds: **actual versus non-actual**, **normal versus abnormal**, and **possible versus impossible**. Below these he listed recurring concrete pairs such as good/bad, life/death, decent/obscene, money/no money and high/low stature. He also noted that most joke oppositions are "local antonyms": GUARD and PRISONER are not opposites in a dictionary, but a joke can set them against each other.

Raskin also called joke-telling **non-bona-fide** communication: speaker and hearer accept that the text need not be true or informative in the usual way. We return to this with Grice below.

Consider this original joke:

> A tourist asks a farmer how to reach the village. "Follow the river for an hour," says the farmer. "Is there a quicker way?" "Yes. Follow it faster."

- Script 1, set up by the question: ROUTE. "A quicker way" means a shorter path.
- Script 2, forced by the answer: SPEED. "A quicker way" means moving faster on the same path.
- Trigger: "faster", the last word.
- Opposition: normal versus abnormal. A helpful local is expected to suggest a shortcut; this one gives a literally true but useless answer.

SSTH explains why this is a joke, but not how it differs from its many relatives. That gap led to the next theory.

## The General Theory of Verbal Humour

Salvatore Attardo and Victor Raskin published the **General Theory of Verbal Humour (GTVH)** in 1991 in the journal *Humor* ("Script theory revis(it)ed: joke similarity and joke representation model"). It keeps script opposition and adds five more **knowledge resources (KRs)**, the parameters you must fix to describe any joke:

| KR | Question it answers | Farmer joke |
|---|---|---|
| Script Opposition (SO) | Which two scripts clash? | ROUTE / SPEED (normal vs abnormal) |
| Logical Mechanism (LM) | What playful "logic" reconciles them? | Literal reading of an ambiguous phrase |
| Situation (SI) | Who, where, what objects? | Countryside, river, asking directions |
| Target (TA) | Who or what is the butt, if anyone? | Mildly the tourist; arguably none |
| Narrative Strategy (NS) | What form? | Dialogue with a question and a reply |
| Language (LA) | Exact wording, punch word position | "Follow it faster", trigger last |

The KRs form a hierarchy, SO > LM > SI > TA > NS > LA: higher KRs constrain lower ones, and **two jokes feel less similar the higher the KR in which they differ**. New wording (LA) gives "the same joke"; a new opposition gives a new joke.

**Logical mechanisms** are the least settled KR. Catalogues include role reversal, false analogy, figure-ground reversal, exaggeration, garden-path priming and the literal reading of an ambiguous element: kinds of "local logic" that work only inside the joke.

**Testing the hierarchy.** Willibald Ruch, Attardo and Raskin (1993) asked several hundred participants to rate the similarity of joke pairs that differed in exactly one KR. Similarity fell as predicted for the lower KRs (LA, NS, TA), but the logical mechanism did not sit where the theory placed it, and the authors discussed whether LM needed reworking or even removing. Raskin later folded scripts into a fuller computational semantics (the Ontological Semantic Theory of Humour). GTVH is a strong descriptive framework whose details remain open to empirical challenge.

Attardo's *Humorous Texts* (2001) extended the framework to long texts, distinguishing the **punch line** that ends a joke from **jab lines** placed anywhere in a narrative, as in novels and sitcoms.

## Where the second reading comes from: phonology and morphology

SSTH needs overlap, and language supplies overlap at every level. Linguists classify puns by which level carries the ambiguity.

**Phonology (sound).** A pun can rest on two words that sound identical but differ in spelling and meaning (**heterographic homophones**), or on words that are only close in sound (**paronyms**, sometimes called imperfect puns).

- Homophone: "The weightlifter took a job in a café, but the customers complained about the long weight." *Weight* and *wait* are pronounced the same in most accents of English.
- Paronym: "Our orchestra's triangle player has strong opinions. Whatever she says has a real ding of truth." *Ding* differs from *ring* in one consonant. The pun works because "a ring of truth" is a fixed phrase, so the hearer recovers the original easily despite the change.

Research on imperfect puns asks how far a word can drift before the pun fails; shared rhythm, shared vowels and a strong fixed phrase all help. The SemEval-2017 pun task (lesson 7) used the split between **homographic** puns (same spelling) and **heterographic** puns (different spellings).

**Morphology (word structure).** Words have internal structure, and a joke can exploit two ways of dividing them.

- Boundary reanalysis: "The marching band asked to see the parade plans early. They said they needed more in formation." *Information* is reanalysed as *in formation*, which is exactly where a marching band wants to be.
- Structural ambiguity inside a word: "The shop sold me an unlockable bike lock. I asked which kind: the kind I can open, or the kind I can't close?" *Unlockable* can be built as [un-[lockable]] ("cannot be locked") or as [[unlock]-able] ("can be unlocked"). The same letters hide two different trees.

## Where the second reading comes from: syntax and lexical semantics

**Syntax (sentence structure).** A sentence can have two grammatical structures. The best-known type is **attachment ambiguity**, where a phrase can attach to different parts of the sentence.

- "The school is selling bicycles to students with broken brakes." The intended structure attaches *with broken brakes* to *bicycles*; the comic structure attaches it to *students*. Dependency treebanks such as Universal Dependencies record this as which word the phrase depends on: two analyses, not two meanings of one word.

**Garden-path** effects are the syntactic cousin of misdirection: the hearer commits to one parse word by word, and a late word forces a re-parse. Many punchlines work this way, which is why the trigger tends to come last.

**Lexical semantics.** Here one word has two senses, and the sentence uses both.

- **Zeugma (syllepsis)**: one verb governs two objects in different senses. "Since my aunt took up knitting she has finished three scarves, a hat and most of my patience." *Finish* means "complete" for the scarves and "use up" for the patience.
- **Literalised idioms**: an idiom's figurative meaning is replaced by its word-for-word one, as with "look after" in: "My neighbour asked me to look after her goldfish for the weekend. I took it very seriously and watched them for hours. Apparently she also expected me to feed them."

## Pragmatics: Grice, flouting and irony

Paul Grice set out his account of conversation in the William James Lectures at Harvard in 1967; the central lecture was published as "Logic and Conversation" in 1975. He proposed a **Cooperative Principle**: make your contribution what the conversation requires at that point. It is spelled out as four maxims:

- **Quantity**: give as much information as needed, and no more.
- **Quality**: try to say only what is true and what you have evidence for.
- **Relation**: be relevant.
- **Manner**: be clear, brief and orderly; avoid obscurity and ambiguity.

Speakers can break a maxim covertly (lying violates Quality) or **flout** it openly, so that the hearer works out an extra meaning, an **implicature**. Grice's own example is a reference letter that praises only a candidate's English and attendance, implying a poor opinion.

Flouting is a rich source of humour:

| Maxim flouted | Original example | Implicature |
|---|---|---|
| Quality | After a three-hour train delay: "Well, that was quick." | The journey was very slow |
| Quantity | "How was your cousin's three-hour slideshow?" "There were biscuits." | Nothing else was worth mentioning |
| Relation | "How was the new restaurant?" "The car park was lovely." | The food was not |
| Manner | "Who ate the cake?" "A cake-related event may have occurred near a person." | The speaker is guilty and evasive |

**Theories of irony.** Grice treated verbal irony as flouting Quality: the speaker says something obviously false, and the hearer infers the opposite. Critics noted that many ironic remarks are not simple opposites. Dan Sperber and Deirdre Wilson (1981) proposed instead that irony is **echoic mention**: the speaker echoes a thought, hope or norm (in the train example, the timetable's promise) while showing a dissociative attitude to it. Herbert Clark and Richard Gerrig (1984) proposed a **pretence theory**: the ironist pretends to be someone who would sincerely say the words, and invites the hearer to see through the pretence. Both explain why irony has a target and an attitude.

**Jokes and the Cooperative Principle.** Raskin's non-bona-fide mode can be read as a switch of maxims: Quality and Manner are relaxed (the story need not be true, ambiguity is welcome), but the joke is still expected to resolve. Without a cue, a joke told in a serious exchange can be mistaken for a lie or a non sequitur.

## Translating humour

Dirk Delabastita, working on puns in translations of Shakespeare (*There's a Double Tongue*, 1993) and in a special issue of the journal *The Translator* on wordplay and translation (1996), set out the main options a translator has for a pun:

- **pun to pun**: find a pun in the target language, perhaps of a different type;
- **pun to non-pun**: keep one meaning and lose the other;
- **pun to related rhetorical device**: replace it with rhyme, alliteration or repetition;
- **pun to zero**: omit the passage;
- **direct copy** or **transference**: keep the source words;
- **compensation**: add a pun elsewhere where the target language allows (non-pun to pun, or zero to pun);
- **editorial techniques**: footnotes or translator's notes.

Attardo (2002, also in *The Translator*) applied GTVH to translation. His suggestion is that a translator should keep as many knowledge resources as possible and, when something must change, change the lowest one that solves the problem. Since LA is at the bottom, rewording is the cheapest change; changing the script opposition gives the reader a different joke.

Corpus studies of real translations, such as Josep Marco's 2010 study of English-Catalan translations of Wilde and Graham Swift, find that translators tend to lose some punning overall. A small case: the *unlockable* joke above would need either a target-language word with two internal structures (pun to pun) or a new absurdity, such as a lock "so secure it refuses to close" (keeping SO, changing LM).

## Worked examples

**Example 1: one joke, six variants (GTVH).** Start from the farmer joke and change one KR at a time.

1. **LA**: "Ask the farmer for a quicker way and he says: follow the river, but faster." Same joke, new words.
2. **NS**: turn it into a riddle. "What is the quickest way to the village if the only path is the river? Follow it faster." Same joke in a different form.
3. **TA**: make the butt a hurried executive in a sports car instead of a tourist. Similar joke, new target.
4. **SI**: move it to a city. A passenger asks a bus driver, "Is there a quicker way to the station?" "Yes. Get off and run." The mechanism (literal reading of "quicker") and the opposition survive.
5. **LM**: keep ROUTE versus SPEED but use exaggeration instead of literal reading: "Is there a quicker way?" "Yes, but you'd have to leave yesterday." Now the logic is impossible time travel, and the joke feels different.
6. **SO**: change the opposition entirely, for example to HELPFUL versus GREEDY: "Is there a quicker way?" "Yes. My tractor. Ten euros." The setting is the same, but the clash is now between friendly advice and a sales pitch, so listeners hear a new joke.

GTVH predicts that judged similarity to the original falls from variant 1 to variant 6. The 1993 data supported this for the lower KRs but not for LM, a result worth replicating with better-controlled materials.

**Example 2: why "Well, that was quick" is ironic (pragmatics).**

1. Context: a train due to take 40 minutes took three hours. Speaker and hearer both know this.
2. What is said: the journey was quick. It is obviously false, so Quality is flouted, not violated (there is no attempt to deceive).
3. Gricean account: the hearer infers the speaker means roughly the opposite: the journey was slow.
4. Echoic account: the remark echoes the timetable's promise of a quick trip and shows the speaker's scorn for that promise. This explains why it sounds like a complaint about the railway, not a neutral report of slowness.
5. Humour analysis: the script overlap is EXPECTED JOURNEY / ACTUAL JOURNEY; the opposition is actual versus non-actual; the target is the railway. The target is an institution, not a person, so the irony is gentle.

## Common mistakes

- Treating "script" as a vague synonym for "topic". A script is a structured body of knowledge with roles, objects and expected events.
- Calling every ambiguity a joke. SSTH needs opposition as well as overlap; most ambiguous sentences are simply misread and corrected.
- Assuming the GTVH hierarchy is proven. The ordering of the top KRs, and the status of the logical mechanism, remain debated.
- Mixing up flouting a maxim (open, meant to be noticed) with violating it (covert).
- Treating irony as "saying the opposite". Echoic and pretence theories show why irony also expresses an attitude towards someone's words or expectations.

## Key terms

- **Script**: a structured chunk of knowledge evoked by a word or situation, with typical participants, objects and events.
- **SSTH**: Raskin's theory that a joke is a text compatible with two opposed scripts.
- **Script-switch trigger**: the element, often an ambiguous word near the end, that forces the change of script.
- **GTVH**: Attardo and Raskin's extension of SSTH with six knowledge resources ordered in a hierarchy.
- **Knowledge resource (KR)**: one of SO, LM, SI, TA, NS and LA, the parameters that describe a joke.
- **Logical mechanism**: the playful pseudo-logic that reconciles the opposed scripts, such as literal reading or false analogy.
- **Paronym (imperfect pun)**: a pun based on words that are similar but not identical in sound.
- **Zeugma**: one word governing two others in two different senses.
- **Implicature**: meaning a hearer infers from how and why something was said, beyond what was literally said.
- **Flouting**: openly breaking a conversational maxim so that the hearer infers an implicature.
- **Echoic mention**: Sperber and Wilson's account of irony as echoing a thought while distancing oneself from it.

## Check yourself

1. State SSTH's two conditions for a text to be a joke.
Answer: The text must be compatible, wholly or partly, with two different scripts, and those scripts must be opposed.

2. List the six GTVH knowledge resources from highest to lowest.
Answer: Script Opposition, Logical Mechanism, Situation, Target, Narrative Strategy, Language.

3. According to GTVH, which pair of jokes should feel more similar: two that differ only in Narrative Strategy, or two that differ only in Situation?
Answer: The pair differing in Narrative Strategy, because NS is lower in the hierarchy than SI.

4. What did Ruch, Attardo and Raskin's 1993 similarity study find about the logical mechanism?
Answer: Its position in the hierarchy was not confirmed, unlike the lower KRs, which raised the question of whether LM needed reworking.

5. Classify the ambiguity in "an unlockable bike lock".
Answer: Morphological: the word can be structured as un-(lockable) or (unlock)-able.

6. A friend is asked about a film and replies, "The seats were comfortable." Which maxim is flouted and what is implied?
Answer: Relation (and arguably Quantity); the implicature is that the film itself was poor.

7. How does the echoic account of irony differ from Grice's?
Answer: Grice treats irony as saying something false to implicate the opposite; Sperber and Wilson treat it as echoing a thought or expectation while showing a mocking or dissociative attitude to it.

8. Which KR should a translator change first, on Attardo's view?
Answer: The lowest one that solves the problem, usually Language.

## Sources and further reading

- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Victor Raskin", "Theories of humor", "Pun", "Zeugma and syllepsis", "Cooperative principle" and "Implicature".
- [Stanford Encyclopedia of Philosophy](https://plato.stanford.edu): the entries "Paul Grice", "Implicature" and "Philosophy of Humor" for the maxims, flouting and theories of humour.
- [Wiktionary](https://en.wiktionary.org): sense lists and pronunciations for checking homographic and heterographic puns, and entries for idioms such as "look after" and "ring of truth".
- [Universal Dependencies 2.19 treebanks](https://universaldependencies.org): the annotation guidelines and English treebanks, to see how attachment choices are represented as different dependency trees.
- [arXiv preprints](https://arxiv.org): the computation and language section (cs.CL) for formal work on scripts and puns, including "A general mechanism of humour" (Javier Martínez) and "Reverse-Engineering Satire, or 'Paper on Computational Humor Accepted Despite Making Serious Advances'" (West and Horvitz), which tests script oppositions on satirical headlines.
