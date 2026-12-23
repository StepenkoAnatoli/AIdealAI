---
title: From words to language models
subject: 0613/natural-language-processing
order: 1
levels: [6, 7]
sources: [d2l, wikipedia-en, wikipedia-he]
further_reading: [arxiv, universal-dependencies]
---
# From words to language models

Natural language processing (NLP) studies how computers read, write and analyse human language. This lesson follows the field's main line: tokenisation, n-gram models, word embeddings, recurrent networks and attention, and evaluation. It then looks at languages other than English, with Hebrew as a detailed case, and at what current models still cannot do. It builds on the artificial-intelligence lesson on language models and transformers.

## Tokenisation

Every NLP system first decides what its units are. Three simple choices each fail in a different way:

- **Words** split on spaces and punctuation: the vocabulary is enormous, every unseen word is "unknown", and many languages (Chinese, Japanese, Thai) do not separate words with spaces at all.
- **Characters**: a tiny vocabulary and no unknown words, but sequences are long and each unit carries little meaning.
- **Bytes**: any text in any script is representable with 256 symbols, but non-Latin scripts take two to four bytes per character in UTF-8.

**Subword tokenisation** sits in between. **Byte-pair encoding (BPE)**, originally a 1990s compression method, was adapted for machine translation by Sennrich, Haddow and Birch ("Neural Machine Translation of Rare Words with Subword Units", 2015). Training starts from characters and repeatedly merges the most frequent adjacent pair, recording each merge; encoding a new word replays the merges in order. **WordPiece** chooses merges by how much they raise the likelihood of the training data rather than by raw frequency. The **unigram language model** method (Kudo, 2018) starts from a large vocabulary and prunes the pieces whose removal hurts likelihood least. **SentencePiece** (Kudo and Richardson, 2018) packages BPE and unigram training to work on raw text, treating the space as an ordinary symbol, so no language-specific word splitter is needed.

Tokenisation has consequences. Numbers may be split inconsistently, which hurts arithmetic, and letters inside a token are hard to count. And the number of tokens per sentence, called **fertility**, varies across languages: Petrov and colleagues ("Language Model Tokenizers Introduce Unfairness Between Languages", 2023) found that the same text translated into different languages could need up to 15 times as many tokens, making some languages slower and more expensive to process and fitting less of them in a context window.

## N-gram language models

A **language model** assigns a probability to a sequence of words w₁ … wₙ. By the chain rule of probability,

`P(w₁ … wₙ) = P(w₁) · P(w₂ | w₁) · P(w₃ | w₁ w₂) · … · P(wₙ | w₁ … wₙ₋₁)`.

The histories grow without limit, so an **n-gram model** makes the Markov assumption that only the last n − 1 words matter. A **bigram** model uses P(wᵢ | wᵢ₋₁), estimated by counting: P(cat | the) = count(the cat) / count(the).

Counting fails on unseen combinations: a perfectly good sentence containing one bigram absent from the training text gets probability zero. **Smoothing** fixes this.

- **Add-k (Laplace when k = 1)**: add k to every count, so P(b | a) = (count(a b) + k) / (count(a) + kV), where V is the vocabulary size. Simple, but too generous to unseen events.
- **Backoff and interpolation**: when the trigram is unreliable, use or mix in the bigram and unigram estimates.
- **Kneser–Ney smoothing** (Kneser and Ney, 1995) subtracts a discount from each seen count and gives the freed probability to lower-order estimates based on how many *different* contexts a word follows. "Francisco" is frequent but almost always follows "San", so it deserves little probability after an unfamiliar word. Modified Kneser–Ney remained the strongest n-gram method for many years.

Language models are compared by **perplexity**, the exponential of the average negative log-probability per token on held-out text: `PPL = exp(−(1/N) Σ ln P(wᵢ | history))`. It is the effective number of equally likely choices the model faces at each step; lower is better. It equals the exponential of the cross-entropy loss used to train neural language models, so perplexity connects the oldest and newest models directly. 

## Word embeddings

The **distributional hypothesis**, associated with the linguists Zellig Harris and J. R. Firth in the 1950s, says that words appearing in similar contexts have similar meanings. **Word2vec** (Mikolov, Chen, Corrado and Dean, "Efficient Estimation of Word Representations in Vector Space", 2013) learnt dense vectors directly with a shallow network. The **skip-gram** variant takes each word in a corpus and tries to predict the words within a small window around it; **CBOW** does the reverse. Predicting a softmax over the whole vocabulary is expensive, so **negative sampling** replaces it with a binary task: for a centre word c with vector v_c, a real context word o with output vector u_o, and k random "negative" words, maximise

`log σ(u_o · v_c) + Σ log σ(−u_neg · v_c)`

pulling real pairs together and pushing random pairs apart. **GloVe** (Pennington, Socher and Manning, 2014) fits vectors so that their dot products match the logarithms of global co-occurrence counts. **FastText** (Bojanowski and colleagues, 2016) represents each word as the sum of vectors for its character n-grams, giving sensible vectors for rare and unseen words, which helps morphologically rich languages.

These vectors showed regularities such as vector("king") − vector("man") + vector("woman") landing near vector("queen"), and absorbed social biases: Bolukbasi and colleagues (2016) showed occupation words lining up with gender directions. Their main limitation is that each word gets one vector, whatever its sense: "bank" by a river and "bank" with money share a point in space.

## Sequence models

**Recurrent neural network** language models (by around 2010) replaced the fixed n-gram window with a hidden state updated word by word, so in principle the whole history could matter. In practice vanishing gradients limited their memory; **LSTM** networks with gates extended it.

The **encoder-decoder** (sequence-to-sequence) design of Sutskever, Vinyals and Le ("Sequence to Sequence Learning with Neural Networks", 2014) used one LSTM to read a source sentence into a vector and another to generate the translation from it. Squeezing a whole sentence into one fixed vector was a bottleneck. Bahdanau, Cho and Bengio ("Neural Machine Translation by Jointly Learning to Align and Translate", 2014) let the decoder look back at all encoder states at every step, weighting them by learnt relevance: the first widely used **attention** mechanism in NLP. In 2018 ELMo (Peters and colleagues) produced **contextual embeddings** from a bidirectional LSTM language model: the vector for "bank" now depended on its sentence.

## Attention and transformers: a recap

The transformer (Vaswani and colleagues, 2017) kept attention and removed recurrence, so all positions are processed in parallel and any two tokens are one step apart. The AI lesson on language models explains the mechanism. Three families followed:

| Family | Training objective | Typical use | Example |
|---|---|---|---|
| Encoder-only | Masked language modelling: predict hidden tokens using both sides | Classification, tagging, retrieval | BERT (Devlin and colleagues, 2018) |
| Decoder-only | Next-token prediction, left to right | Generation, chat | GPT series, Qwen3 |
| Encoder-decoder | Map input text to output text | Translation, summarisation | T5 (Raffel and colleagues, 2019) |

The workflow changed in two steps. First, **pretrain then fine-tune**: one large pretrained model, adapted with a small labelled set per task, beat specialised architectures across the board. Second, **prompting**: sufficiently large decoder models can do many tasks from instructions and a few examples in the prompt, with no task-specific training at all. Classic tasks (tagging, named-entity recognition, parsing, sentiment) are often solved this way now, though small fine-tuned encoders remain cheaper and often more accurate for narrow, high-volume jobs.

## Evaluation

- **Intrinsic**: perplexity, which does not guarantee useful behaviour.
- **Classification and tagging**: accuracy, precision, recall and F1 against human labels, reported per class when classes are imbalanced. Benchmark suites such as GLUE (2018) bundle many tasks; modern models saturated them quickly.
- **Generation against references**: **BLEU** (Papineni and colleagues, 2002) counts n-gram overlap with reference translations, with counts clipped so repeating a word cannot inflate the score, and a **brevity penalty** for short outputs. ROUGE (Lin, 2004) is a recall-oriented relative for summaries; chrF compares character n-grams, which suits morphologically rich languages. All reward surface overlap, so a correct paraphrase can score badly.
- **Human and model judges**: people rating outputs is most valid but slow; a strong model as judge is cheaper but has biases, such as preferring longer answers.

Two traps run through all of these. **Contamination**: benchmark items leak into web-scale training data, inflating scores. **Construct validity**: a benchmark may not measure the ability its name suggests.

## Multilingual NLP and Hebrew

Most of the world's roughly 7,000 languages have little digital text. Multilingual models such as multilingual BERT and XLM-R (Conneau and colleagues, 2019) train one model on many languages; knowledge transfers from high-resource to low-resource languages surprisingly well, but with a fixed model size, adding languages eventually lowers quality for each one (the "curse of multilinguality" in the XLM-R paper).

Hebrew shows the typical difficulties clearly.

- **Script**: Hebrew is written right to left in an abjad of 22 letters (five with special final forms), and vowels are usually omitted. Vowel points (niqqud) appear mainly in poetry, children's books and religious texts.
- **Ambiguity**: without vowels, one written word can be several words. ספר can be read as *sefer* (book), *sapar* (barber), *safar* (he counted) or *sfar* (border region). Context must decide.
- **Prefixes**: the conjunction ו (and), the article ה (the), the prepositions ב (in), כ (as), ל (to), מ (from) and the relative ש (that) attach to the next word. One space-separated word can be a whole phrase: וכשהלכתי is ו + כש + הלכתי, "and when I went". Some prefixes even hide letters: בבית can mean "in a house" or "in the house", because the article merges into ב and only the unwritten vowel differs.
- **Morphology**: most words are built from a root of usually three consonants placed in patterns. כתב (write) gives כתבתי (I wrote), מכתב (letter) and כתובת (address).

Consequences for NLP: splitting on spaces mixes several grammatical words in one token; a word-level vocabulary explodes; and a parser must first decide how to segment, which depends on the parse itself. Hebrew is also encoded with two bytes per letter in UTF-8, and tokenisers trained mostly on English text tend to need more tokens per Hebrew sentence. Dedicated resources help: Universal Dependencies includes annotated Hebrew treebanks; Hebrew Wikipedia supplies open text; and Hebrew-specific pretrained encoders such as AlephBERT (Seker and colleagues, 2021) and DictaBERT (Shmidman, Shmidman and Koppel, 2023), which also released models for prefix segmentation and morphological tagging, outperform multilingual models on Hebrew benchmarks. Mixed Hebrew and English text also raises bidirectional display problems.

## Limitations

Fluent output is not understanding of the kind people have. Current language models produce confident errors (hallucinations); reflect biases in their training text; can be derailed by rewording a question; handle negation, counting and long chains of reasoning unreliably; know little about events after their training data; and perform worse in low-resource languages and dialects. Whether scaling alone will remove these limits, or whether new ideas such as grounding in perception, explicit reasoning or retrieval are needed, is an open and actively debated question.

## Worked examples

**Example 1: training BPE.** Word counts: "low" 5, "lower" 2, "newest" 6, "widest" 3. Each word starts as characters plus an end marker `_`.

```python
from collections import Counter

# word frequencies; each word is a tuple of symbols ending with "_" (end of word)
corpus = {"low": 5, "lower": 2, "newest": 6, "widest": 3}
words = {tuple(w) + ("_",): c for w, c in corpus.items()}

for step in range(1, 6):
    pairs = Counter()
    for symbols, count in words.items():
        for a, b in zip(symbols, symbols[1:]):
            pairs[(a, b)] += count
    (a, b), freq = max(pairs.items(), key=lambda kv: kv[1])   # first-seen wins ties
    print(f"merge {step}: {a} + {b} -> {a + b}  (seen {freq} times)")
    merged = {}
    for symbols, count in words.items():
        out, i = [], 0
        while i < len(symbols):
            if i + 1 < len(symbols) and (symbols[i], symbols[i + 1]) == (a, b):
                out.append(a + b); i += 2
            else:
                out.append(symbols[i]); i += 1
        merged[tuple(out)] = count
    words = merged

for symbols in words:
    print(" ".join(symbols))
```

In step 1 the pairs e+s, s+t and t+_ all occur 9 times (6 in "newest" plus 3 in "widest"); the tie is broken by order. The five merges are e+s, es+t, est+_, l+o and lo+w, leaving `low _`, `low e r _`, `n e w est_` and `w i d est_`. A new word such as "lowest" is encoded by replaying the merges: `low est_`.

**Example 2: a smoothed bigram model.** Training sentences, with start and end markers: "<s> the cat sat </s>", "<s> the dog sat </s>", "<s> the cat ran </s>". The predictable vocabulary is {the, cat, dog, sat, ran, </s>}, so V = 6. With add-one smoothing:
- P(cat | the) = (2 + 1) / (3 + 6) = 1/3; P(dog | the) = (1 + 1) / 9 = 2/9.
- P(ran | dog) = (0 + 1) / (1 + 6) = 1/7: never seen, but not zero.
- For "<s> the dog ran </s>": P(the | <s>) = 4/9, P(dog | the) = 2/9, P(ran | dog) = 1/7, P(</s> | ran) = 2/7. The product is 16/3,969 ≈ 0.00403 over 4 predictions, so perplexity = (3,969/16)^(1/4) ≈ 3.97.
- The scrambled "<s> ran the dog </s>" gets perplexity ≈ 6.67: the model prefers the grammatical order.

**Example 3: BLEU by hand.** Reference: "the cat sat on the mat" (6 words). Candidate: "the the the cat" (4 words), using unigrams and bigrams with equal weight.
- Unigrams: "the" appears 3 times but only twice in the reference, so it is clipped to 2; "cat" counts 1. Precision = 3/4 = 0.75.
- Bigrams: "the the" twice (not in the reference) and "the cat" once (in it). Precision = 1/3.
- Brevity penalty: the candidate is shorter, so BP = exp(1 − 6/4) = exp(−0.5) ≈ 0.607.
- Score = 0.607 × √(0.75 × 1/3) = 0.607 × 0.5 ≈ 0.303.

**Example 4: Hebrew in bytes.** "hello" is 5 characters and 5 UTF-8 bytes; "שלום" is 4 letters and 8 bytes; וכשהלכתי is 8 letters, 16 bytes, and three grammatical words. A byte-level tokeniser with few Hebrew merges starts from two symbols per letter, against one for English.

## Common mistakes

- Comparing perplexities computed with different tokenisers or test sets.
- Treating a high BLEU or ROUGE score as proof of a correct or fluent output.
- Assuming spaces mark words; in Hebrew and Arabic a space-separated unit is often several words, and in Chinese there are no spaces.
- Using one static vector per word and expecting it to capture different senses.
- Forgetting that embeddings and language models absorb biases from their training text.

## Key terms

- **Token**: a unit of text, such as a word, subword, character or byte, with an integer id.
- **Byte-pair encoding**: building a subword vocabulary by repeatedly merging the most frequent adjacent pair.
- **N-gram model**: a language model that conditions only on the previous n − 1 tokens.
- **Perplexity**: the exponential of average negative log-likelihood per token; lower is better.
- **Word embedding**: a dense vector representing a word, learnt from its contexts.
- **BLEU**: a translation metric based on clipped n-gram precision with a brevity penalty.
- **Fertility**: the average number of tokens a tokeniser produces per word in a language.
- **Niqqud**: the Hebrew vowel points, usually omitted in ordinary text.

## Check yourself

1. Why does a pure word-level vocabulary work badly for a model that must read Hebrew or Turkish?
Answer: These languages build many word forms with prefixes, suffixes and patterns, so most forms are rare or unseen and the vocabulary becomes enormous.

2. What problem does smoothing solve in an n-gram model?
Answer: Unseen n-grams would get probability zero, making any sentence containing one impossible; smoothing reserves some probability for them.

3. A model has an average cross-entropy of 2 nats per token on a test set. What is its perplexity?
Answer: e² ≈ 7.39.

4. What limitation of word2vec vectors did contextual embeddings remove?
Answer: Each word had a single vector regardless of sense; contextual embeddings give a different vector depending on the sentence.

5. Why did Bahdanau-style attention help the encoder-decoder model?
Answer: The decoder no longer depended on one fixed vector for the whole source sentence; at each step it could weight all encoder states by relevance.

6. Why does BLEU clip n-gram counts?
Answer: So that repeating a word that appears in the reference cannot increase the score beyond the number of times it appears there.

7. Give two reasons Hebrew is harder to process than English for a tokenizer trained mostly on English.
Answer: Any two of: vowels are omitted, so words are ambiguous; prefixes attach to words, so one space-separated unit can be several words; each letter takes two bytes in UTF-8; and English-trained merges cover Hebrew poorly, so it needs more tokens.

## Sources and further reading

- [Dive into Deep Learning](https://d2l.ai): chapters on language models, word2vec, GloVe, subword embeddings, sequence-to-sequence learning and BERT, with code.
- [arXiv preprints](https://arxiv.org): "Neural Machine Translation of Rare Words with Subword Units" (Sennrich, Haddow and Birch, 2015); "Efficient Estimation of Word Representations in Vector Space" (Mikolov and others, 2013); "Neural Machine Translation by Jointly Learning to Align and Translate" (Bahdanau, Cho and Bengio, 2014); "Language Model Tokenizers Introduce Unfairness Between Languages" (Petrov and others, 2023); "AlephBERT: A Hebrew Large Pre-Trained Language Model to Start-off your Hebrew NLP Application With" (Seker and others, 2021); "DictaBERT: A State-of-the-Art BERT Suite for Modern Hebrew" (Shmidman, Shmidman and Koppel, 2023).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Byte-pair encoding", "Word2vec", "Perplexity", "BLEU" and "Hebrew alphabet".
- [Universal Dependencies 2.19 treebanks](https://universaldependencies.org): grammatically annotated sentences in over 100 languages, including Hebrew; check each treebank's licence file before reuse, since some are non-commercial.
- [Hebrew Wikipedia (parquet, 2023-11-01)](https://he.wikipedia.org): open Hebrew text, and articles on Hebrew grammar (in Hebrew).
