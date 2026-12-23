---
title: Language models and transformers
subject: 0613/artificial-intelligence
order: 4
levels: [6, 7]
sources: [d2l, wikipedia-en]
further_reading: [udl, arxiv]
---
# Language models and transformers

A language model is a neural network that predicts the next piece of text. Trained on enough text and then adjusted to follow instructions, such a model can answer questions, summarise, translate and write code. This lesson explains how: text is split into tokens, tokens become vectors called embeddings, and the transformer architecture uses attention to let every token draw on every earlier one. It then covers how models are pretrained and fine-tuned (including reinforcement learning from human feedback), and the engineering that lets a small model such as Qwen3 run on a phone: quantisation, the GGUF file format, llama.cpp, LoRA adapters and retrieval-augmented generation. It builds on lesson 3 (neural networks, backpropagation, softmax).

## Tokens: how text becomes numbers

Text must first be cut into **tokens**, each with an integer id. Whole words would need a huge vocabulary and fail on new words or typos; single characters make sequences very long. Modern models use **subword** tokens, usually built with **byte-pair encoding (BPE)**: start with single characters (or bytes, so any script can be encoded), repeatedly merge the most frequent adjacent pair in a large text into a new token, and stop at the chosen vocabulary size.

Common words become one token; rare words are split into pieces (for example "unbelievably" might become "un", "believ", "ably"). Qwen3 models have an embedding table with 151,936 rows, one per possible token id.

Consequences: a token is not a word (in English a token is roughly three-quarters of a word on average, and languages less represented in tokenizer training, Hebrew among them, often need more tokens for the same meaning); a model's **context length** (Qwen3-1.7B: 32,768 tokens) is counted in tokens; and because the model sees tokens, not letters, counting letters in a word can trip it up.

## Embeddings: tokens as vectors

Each token id selects one row of an **embedding matrix**, a learned vector of numbers (2,048 numbers per token in Qwen3-1.7B). Training places tokens used in similar ways close together in this space, so the geometry carries meaning.

Closeness is usually measured by **cosine similarity**, the cosine of the angle between two vectors:

`cos(a, b) = (a · b) / (|a| |b|)`

It is 1 for vectors pointing the same way, 0 for perpendicular ones and −1 for opposite ones. For a = (1, 2, 0) and b = (2, 3, 1): a · b = 2 + 6 + 0 = 8, |a| = √5 ≈ 2.236, |b| = √14 ≈ 3.742, so cos ≈ 8 / 8.367 ≈ 0.956, very similar. For a and c = (−1, 0, 2): a · c = −1, |c| = √5, so cos = −1/5 = −0.2, slightly opposed.

An **embedding model** can likewise turn a whole sentence or document into one vector, the basis of semantic search and of retrieval-augmented generation.

A token's starting embedding is the same everywhere ("bank" by a river or for money); the transformer's layers then mix in context.

## Attention

**Attention** lets each position gather information from other positions, weighting them by relevance. Each token's vector is multiplied by three learned matrices to produce:
- a **query** q: what this position is looking for;
- a **key** k: what this position offers to be matched against;
- a **value** v: the information it passes on if chosen.

For queries Q, keys K and values V (one row per token), **scaled dot-product attention** is

`Attention(Q, K, V) = softmax(Q Kᵀ / √d) V`

1. `Q Kᵀ` gives a score for every pair of positions: how well query i matches key j.
2. Dividing by √d (d is the key length) keeps scores from growing with vector size, which would make softmax too peaked.
3. Softmax along each row turns scores into weights that are positive and sum to 1.
4. Each output is the weighted average of the value vectors.

In a model that generates text left to right, a **causal mask** sets the scores for future positions to minus infinity before the softmax, so each token can only attend to itself and earlier tokens. Otherwise the model could "cheat" by looking at the word it is supposed to predict.

**Multi-head attention** runs several attentions in parallel with different learned matrices (one head might track grammar, another what a pronoun refers to) and joins their outputs. **Grouped-query attention (GQA)** lets several query heads share one key/value head to save memory: Qwen3-1.7B has 16 query heads but 8 key/value heads.

## The transformer

The transformer was introduced in "Attention Is All You Need" (Vaswani and others, submitted to arXiv on 12 June 2017) for translation. Today's chat models use the **decoder-only** form: a stack of identical **blocks** (28 in Qwen3-1.7B), each containing:

1. **Normalisation** (RMSNorm in Qwen3) of the incoming vectors.
2. **Masked multi-head self-attention**, with a **residual connection** adding the input back: `x = x + Attention(norm(x))`.
3. Another normalisation, then a **feed-forward network** applied to each position separately (two or three matrices with a nonlinearity such as SiLU between them), again with a residual: `x = x + FFN(norm(x))`.

Attention by itself ignores word order, so **position information** is added. Qwen3, like many current models, uses **rotary position embeddings (RoPE)**: query and key vectors are rotated by a position-dependent angle, so scores depend on how far apart two tokens are.

After the last block, the vector at the final position is multiplied by an output matrix to give one score (**logit**) per token in the vocabulary, and softmax turns these into probabilities for the next token.

**Generating text** repeats one loop: predict, choose a token, append it, predict again. Always choosing the most likely token (**greedy decoding**) tends to repeat itself, so tokens are usually **sampled**. **Temperature** T divides the logits before softmax: T below 1 sharpens the distribution, T above 1 flattens it. For logits (2, 1, 0): at T = 1 the probabilities are about (0.665, 0.245, 0.090); at T = 0.5 about (0.867, 0.117, 0.016); at T = 2 about (0.506, 0.307, 0.186). **Top-p** sampling keeps only the smallest set of tokens whose probabilities add up to p (say 0.9) and samples from those.

To avoid recomputing everything at each step, the keys and values of earlier tokens are stored in a **KV cache**. Its size grows with the context length, which matters on a phone (see the worked example).

## Pretraining, fine-tuning and RLHF

Training a chat model usually has three stages.

**1. Pretraining.** The model learns to predict the next token on a vast amount of text (web pages, books, code), using the cross-entropy loss from lesson 2 at every position. This is self-supervised: the text supplies its own labels. Qwen3's announcement reports about 36 trillion tokens of pretraining data. The result, a **base model**, knows a lot about language and the world but simply continues text; asked a question, it might continue with more questions.

**2. Supervised fine-tuning (SFT).** The model is trained further on a much smaller set of example conversations: instructions paired with good responses written or checked by people. It learns the format and manner of a helpful assistant.

**3. Preference tuning.** **Reinforcement learning from human feedback (RLHF)**, in outline:
- The model writes several answers to each prompt; people rank them.
- A **reward model** (another network) is trained to predict those rankings.
- The language model is then optimised with reinforcement learning (classically the PPO algorithm) to produce answers the reward model scores highly, with a penalty for drifting too far from the SFT model so that it does not learn to "game" the reward model.

The approach was developed in research on learning from human preferences (Christiano and others, 2017) and applied to language models in InstructGPT (Ouyang and others, 2022), which reported that people preferred the outputs of a 1.3-billion-parameter tuned model over those of the 175-billion-parameter GPT-3. Simpler alternatives such as **direct preference optimisation (DPO, 2023)** learn from the preference pairs without a separate reward model. Some recent models are also trained with reinforcement learning on tasks whose answers can be checked automatically, such as maths and code, which encourages step-by-step reasoning; Qwen3 offers a "thinking" mode of this kind that can be switched on or off.

None of these stages guarantees truth: the model learns what good answers look like, so it can still produce fluent errors (lesson 5).

## Running small models on phones: quantisation, GGUF and llama.cpp

A model's weights normally take 16 bits each (bfloat16 or float16). Qwen3-1.7B has about 1.72 billion parameters, so its weights alone fill about 3.4 GB in 16-bit form, too much for comfortable use on many phones. **Quantisation** stores each weight with fewer bits.

The common idea is **block quantisation**: split the weights into small blocks (say 32 numbers), keep one scale factor per block, and store each weight as a small integer multiplied by the scale when used. A 4-bit integer has only 16 levels, so precision is lost, but good schemes lose surprisingly little quality, especially at 5 to 8 bits. Small models suffer more from very low bit counts than large ones.

**llama.cpp** is an open-source (MIT-licensed) C/C++ program for running language models on ordinary computers and phones without a big GPU. Georgi Gerganov released it in March 2023. In August 2023 the project introduced **GGUF**, a single-file format that holds the quantised weights together with the metadata needed to run them (architecture, tokenizer, chat template). GGUF supports quantisation from about 1.5 to 8 bits per weight as well as 16- and 32-bit floats. File names show the scheme: `Q8_0` is plain 8-bit blocks; `Q4_K_M` is a 4-bit "k-quant" scheme that keeps some sensitive tensors at higher precision.

The KV cache, working buffers and the app need memory too, so a phone needs comfortably more free memory than the file size.

## LoRA adapters

Fine-tuning all the weights of a model is expensive, and each fine-tuned copy is as large as the original. **Low-rank adaptation (LoRA)**, introduced by Hu and others in 2021, freezes the original weights and learns a small correction for selected weight matrices:

`W' = W + B A`

If W is d × d, then B is d × r and A is r × d, with a small **rank** r such as 8 or 16. Only A and B are trained. The product BA is a full d × d matrix, but it is constrained to be "low rank", which turns out to be enough for many adaptations (a new style, a narrow task, a new output format). The LoRA paper reported reducing the number of trainable parameters for GPT-3 by about 10,000 times compared with full fine-tuning.

Training needs far less memory, the adapter file is tiny, and several adapters can share one base model. llama.cpp can load LoRA adapters alongside a GGUF model, or they can be merged into the weights.

## Retrieval-augmented generation (RAG)

A model knows only what was in its training data, up to its training cut-off, and a small model remembers much less than a large one. **Retrieval-augmented generation**, named in a 2020 paper by Lewis and others, gives the model relevant text at question time:

1. **Prepare**: split a document collection (for Aidal, its knowledge folder of lessons) into chunks of a few hundred tokens and compute an embedding vector for each chunk.
2. **Retrieve**: embed the user's question and find the chunks whose vectors are most similar (often combined with ordinary keyword search).
3. **Generate**: put the best chunks into the prompt with an instruction such as "answer using these passages and say which one you used".

RAG lets a small model answer from current, checkable sources, cite them, and be corrected by fixing a document instead of retraining. Its limits: if retrieval misses the right chunk, the answer will be wrong or made up; retrieved text uses up the context window; and the model may still blend in its own mistaken beliefs. Test retrieval quality separately from answer quality.

## Worked examples

**Example 1: attention by hand.**

Three tokens have 2-dimensional queries, keys and values (d = 2, √d ≈ 1.414):
- Q = K: token 1 (1, 0), token 2 (0, 1), token 3 (1, 1).
- V: token 1 (1, 0), token 2 (0, 2), token 3 (3, 3).

Compute the output for token 3 (with a causal mask it may look at tokens 1 to 3, i.e. all of them).
1. Scores q₃ · kⱼ: with token 1: 1×1 + 1×0 = 1; with token 2: 1; with itself: 1 + 1 = 2.
2. Scale by √2: 0.707, 0.707, 1.414.
3. Softmax: e^0.707 ≈ 2.028, e^0.707 ≈ 2.028, e^1.414 ≈ 4.113; total ≈ 8.169. Weights ≈ 0.248, 0.248, 0.503 (they add to 1, allowing for rounding).
4. Output = 0.248 × (1, 0) + 0.248 × (0, 2) + 0.503 × (3, 3) ≈ (0.248 + 1.510, 0.497 + 1.510) ≈ (1.759, 2.007).

Token 3 attends most to itself, because its own key matches its query best, so its output is pulled towards its value (3, 3). (NumPy gives (1.7587, 2.0070).)

**Example 2: will it fit on a phone?**

Qwen3-1.7B: about 1.72 billion parameters, 28 layers, 8 key/value heads of size 128.

1. 16-bit weights: 1.72 × 10⁹ × 2 bytes ≈ 3.45 GB.
2. Ideal 4-bit weights: 1.72 × 10⁹ × 0.5 bytes ≈ 0.86 GB. Real files are larger because of block scales and higher-precision tensors: published GGUF conversions of this model are about 1.83 GB for Q8_0 and about 1.11 GB for Q4_K_M (roughly 5.1 bits per weight on average).
3. KV cache per token, stored in 16-bit: 2 (keys and values) × 28 layers × 8 heads × 128 numbers × 2 bytes = 114,688 bytes = 112 KiB.
4. For a 4,096-token conversation: 114,688 × 4,096 ≈ 470 MB. For the full 32,768-token context: about 3.76 GB, more than the 4-bit weights themselves.

So a 4-bit Qwen3-1.7B with a few thousand tokens of context needs roughly 1.6 GB plus overheads, practical on many recent phones; the full context is not. On-device apps therefore limit context length, and llama.cpp can also quantise the KV cache.

**Example 3: LoRA savings.** Qwen3-1.7B's hidden size is 2,048. A full 2,048 × 2,048 matrix has 4,194,304 weights. A rank-8 LoRA adds B (2,048 × 8) and A (8 × 2,048): 2 × 2,048 × 8 = 32,768 trainable weights, about 0.78 percent of the matrix.

## Common mistakes

- Equating tokens with words or characters, and so misjudging context limits and costs.
- Thinking the model "looks up" facts. A plain language model generates likely text; only retrieval or tools give it sources.
- Assuming quantisation is free: quality drops, gently at 8 bits, more at 3 to 4 bits.
- Budgeting memory for weights only and forgetting the KV cache, which grows with context.
- Believing RLHF teaches truth. It teaches what raters prefer, which usually but not always coincides with correct.
- Expecting RAG to fix bad retrieval; garbage in, garbage out.

## Key terms

- **Token**: a unit of text (often a subword) with an integer id.
- **Embedding**: a learned vector representing a token or a piece of text.
- **Attention**: computing each position's output as a weighted average of value vectors, weighted by query-key match.
- **Causal mask**: blocking attention to future positions.
- **Transformer**: an architecture of stacked blocks of attention and feed-forward layers with residual connections and normalisation.
- **Temperature**: a divisor of the logits controlling how random sampling is.
- **KV cache**: stored keys and values of earlier tokens, reused during generation.
- **Pretraining / fine-tuning**: learning next-token prediction on huge text / further training on a smaller, targeted dataset.
- **RLHF**: tuning a model with reinforcement learning against a reward model trained on human preferences.
- **Quantisation**: storing weights with fewer bits to save memory and time.
- **GGUF**: llama.cpp's single-file format for (usually quantised) models and their metadata.
- **LoRA**: fine-tuning by learning a low-rank correction BA to frozen weights.
- **RAG**: retrieving relevant documents and adding them to the prompt before generating.

## Check yourself

1. Why do language models use subword tokens rather than whole words?
Answer: Whole words need a huge vocabulary and cannot handle new or misspelt words; characters make sequences very long; subwords balance the two.

3. Why are attention scores divided by √d?
Answer: Dot products grow with vector length; scaling keeps the softmax from becoming too peaked, which would make gradients tiny.

4. What does a causal mask prevent?
Answer: It stops a position from attending to later positions, so the model cannot see the token it is meant to predict.

5. Lowering the temperature from 1 to 0.5 does what to the sampling distribution?
Answer: It sharpens it, giving the most likely tokens even more probability and making output more predictable.

6. What are the three usual training stages of a chat model?
Answer: Pretraining on next-token prediction, supervised fine-tuning on example conversations, and preference tuning such as RLHF or DPO.

7. A model has 4 billion parameters. Roughly how much memory do ideal 4-bit weights need, and why will the real file be bigger?
Answer: 4 × 10⁹ × 0.5 bytes = 2 GB; block scale factors and tensors kept at higher precision add more.

8. Give one strength and one weakness of retrieval-augmented generation.
Answer: Strength: answers can draw on current, citable documents without retraining. Weakness: if retrieval misses the right passage, the answer can be wrong or invented.

## Sources and further reading

- [Dive into Deep Learning](https://d2l.ai): chapters on attention mechanisms, transformers and pretraining, with code.
- [Simon Prince, Understanding Deep Learning](https://udlbook.github.io/udlbook/): the transformers chapter explains self-attention and positional encoding with clear diagrams.
- [arXiv preprints](https://arxiv.org): "Attention Is All You Need" (Vaswani and others, 2017), "Training language models to follow instructions with human feedback" (Ouyang and others, 2022), "LoRA: Low-Rank Adaptation of Large Language Models" (Hu and others, 2021) and "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks" (Lewis and others, 2020).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles on the transformer architecture, byte-pair encoding and llama.cpp.
