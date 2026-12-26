---
title: Open models and open data
subject: 0613/artificial-intelligence
order: 6
levels: [6, 7]
sources: [wikipedia-en, eur-lex]
further_reading: [arxiv]
---
# Open models and open data

When people call an AI model "open", they can mean very different things: that you can download its weights, that you can read the code that trained it, that you can inspect its training data, or that its licence lets you use it for anything, including selling a product. This lesson separates those meanings, explains the Open Source Initiative's Open Source AI Definition, looks at fully open models trained on open data (AI2's OLMo with Dolma, EleutherAI's Pythia with the Pile, and TII's Falcon with RefinedWeb), contrasts them with open-weight models under restrictive licences, and shows how to check a model's licence before building on it. It matters for anyone shipping AI: an app that runs a model on a phone, as Aidal does, is redistributing that model, and the licences of both the model and its data decide what the app may do.

## What can be "open" about a model

A trained language model is the product of many parts. Any of them can be published or kept private:

| Component | What it is | Why it matters |
|---|---|---|
| Weights (parameters) | The learned numbers | Needed to run or fine-tune the model |
| Inference code | Code that runs the model | Needed to use the weights |
| Training code and recipe | Code, settings, data mixture and order | Needed to reproduce or study training |
| Training data | The text the model learned from | Needed to audit bias, copyright, contamination |
| Data documentation | Where data came from and how it was filtered | Lets others judge the data even if it cannot be shared |
| Checkpoints and logs | Intermediate weights and training curves | Let researchers study how abilities emerge |
| Evaluations | Benchmarks and results | Let claims be checked |
| Licence | The legal terms for each part | Decides what anyone may actually do |

Models fall along a gradient:

- **Closed (API-only)**: you send text to a company's server and receive a reply; you never get the weights.
- **Open weights, restrictive licence**: you can download the weights, but the licence limits who may use them or for what.
- **Open weights, permissive licence**: weights under a licence such as Apache 2.0 or MIT, which allow commercial use, modification and redistribution; data and training code may still be secret.
- **Fully open**: weights, code and data (or detailed data information) all released under open terms.

The word "open" in marketing often hides where on this gradient a model really sits. Researchers have criticised this as "open-washing". The Model Openness Framework (Matt White and colleagues, 2024) proposed three ranked classes, from open models (weights and basic documentation) up to open-science models that release data, code, checkpoints and papers, each under open licences. Stanford's Foundation Model Transparency Index (2023) took a related approach, scoring developers on what they disclose.

## The Open Source AI Definition

For software, "open source" has had a precise meaning for decades, maintained by the **Open Source Initiative (OSI)**: the licence must allow anyone to use, study, modify and share the software for any purpose, with no discrimination against people or fields of use. Licences that forbid, say, military use or use by large companies are therefore not open source, however generous they look.

On 28 October 2024 the OSI released the **Open Source AI Definition 1.0**. It carries the same four freedoms over to AI systems: freedom to **use** the system for any purpose without asking permission, to **study** how it works, to **modify** it for any purpose, and to **share** it with or without changes. Exercising those freedoms needs the "preferred form for making modifications", which the definition says must include three elements:

1. **Data information**: enough detail about the training data that a skilled person could build a substantially equivalent system. This includes listing public training data and where to get it, listing data available from third parties (even for a fee), and fully describing any data that cannot be shared: its origin, scope, how it was selected, labelled and filtered.
2. **Code**: the complete source code used to train and run the system.
3. **Parameters**: the weights, made available under terms the OSI approves.

The most debated choice is that the definition requires data *information*, not the data itself. Supporters argue that some valuable data (medical records, for example) can never be published, and that demanding full data would leave almost no model qualifying. Critics argue that without the actual data nobody can truly study or reproduce a model, so the definition is too weak; others in industry found it too demanding. Both views are held by serious people, and the debate continues.

## Fully open models trained on open data

A few projects release almost everything. They are the best tools for research and the safest foundations for commercial products, because each part's terms can be checked.

**OLMo and Dolma (Allen Institute for AI, AI2).** "OLMo: Accelerating the Science of Language Models" (Dirk Groeneveld and colleagues, February 2024) released weights, training and evaluation code and training data, with the weights under the Apache 2.0 licence. The data, **Dolma** (Luca Soldaini and colleagues, 2024), is a corpus of about three trillion English tokens drawn from web pages, scientific papers, code, public-domain books, social media and encyclopedic material, documented in detail along with the toolkit used to build it. Dolma was first released under AI2's own ImpACT licence and moved to the more permissive **ODC-BY** (Open Data Commons Attribution) licence on 15 April 2024. OLMo 2 ("2 OLMo 2 Furious", December 2024) followed at 7, 13 and 32 billion parameters, again with weights, data, code, logs and thousands of intermediate checkpoints.

**Pythia and the Pile (EleutherAI).** "Pythia: A Suite for Analyzing Large Language Models Across Training and Scaling" (Stella Biderman and colleagues, April 2023) is a set of 16 models from 70 million to 12 billion parameters, all trained on the same public data in exactly the same order, with 154 checkpoints for each model, under Apache 2.0. It was built for science: because every model saw identical data, researchers can study how memorisation or bias develops with scale and training time. The data, **the Pile** (Leo Gao and colleagues, 2020), is an 825 GiB English corpus made of 22 subsets, many from academic and professional sources. "Open data" has limits here: the Pile mixes sources under different terms, and one subset, Books3, contained copyrighted books and became the subject of copyright complaints and lawsuits in 2023. Pythia's weights are permissively licensed, but anyone reusing the Pile itself must think about the rights in each part.

**Falcon and RefinedWeb (Technology Innovation Institute, TII, Abu Dhabi).** "The RefinedWeb Dataset for Falcon LLM" (Guilherme Penedo and colleagues, 2023) argued that carefully filtered and deduplicated web data alone can train models as good as those trained on curated mixtures. TII obtained about five trillion tokens from Common Crawl and released a 600-billion-token extract under **ODC-By 1.0**. Falcon-40B was released in 2023 under a TII licence that required royalties for some commercial use; on 31 May 2023 TII re-released it under Apache 2.0. The later Falcon-180B (September 2023) came under its own TII licence with an acceptable-use policy and extra conditions, so even one family can have different terms per model. Falcon shows that licences change over time, in either direction.

Newer examples include Hugging Face's **FineWeb** (2024), a 15-trillion-token web dataset under ODC-By whose every processing choice is documented and tested, and the SmolLM models trained on such data.

## Open-weight models with restrictive licences

Many widely used models release weights under custom licences that are not open source in the OSI sense:

- **Meta's Llama 2** (July 2023) came with a community licence that allowed commercial use but required companies whose products had more than 700 million monthly active users to ask Meta for a separate licence, imposed an acceptable-use policy, and (in Llama 2's version) barred using its outputs to improve other large language models. Later Llama versions use similar community licences. On Hugging Face, Llama models are gated: you must accept the terms before downloading.
- **Google's Gemma** models are released under the Gemma Terms of Use, which include a prohibited-use policy that passes on to anyone who redistributes or fine-tunes them.
- **Responsible AI Licences (RAIL)**, used for BLOOM (BigScience, 2022) among others, allow broad use but list forbidden purposes. Supporters see these as a way to release powerful models while discouraging harm; critics note that use restrictions break the "any purpose" freedom and create legal uncertainty for downstream users.

Licence terms can also differ within one family. Alibaba's **Qwen3** models (released April 2025, from 0.6 to 235 billion parameters, technical report May 2025) are all under Apache 2.0, while some earlier Qwen releases used Qwen's own licences for certain sizes. Never assume a newer or smaller model has the same terms as its siblings.

Note that a permissive weights licence says nothing about the training data. Qwen3's weights are Apache 2.0, but its training data is not published, so on the gradient above it is open-weight and permissive, not fully open.

## Why licences matter for a product that may be sold

Suppose you build an assistant and later want to sell it. Several layers of rights are involved:

- **The weights licence.** Apache 2.0 and MIT allow commercial use, modification and redistribution, with conditions: keep the licence and copyright notices, and (Apache 2.0) state significant changes. Apache 2.0 also grants a patent licence from contributors. A non-commercial licence (for example Creative Commons BY-NC) forbids selling, full stop.
- **Inherited terms.** A fine-tuned model or a converted file (such as a GGUF quantisation made by a third party) is normally a derivative of the base model and carries its licence. A fine-tune of Llama is still under the Llama licence, whatever the uploader's page says.
- **The data licences.** Data you use for fine-tuning or for a knowledge base has its own terms. **CC0** and public-domain material carry no conditions. **CC BY** and **ODC-By** require attribution. **CC BY-SA** also requires that adapted material be shared under the same licence. **NC** (non-commercial) and **ND** (no derivatives) terms block a commercial product or any adaptation.
- **Output and use restrictions.** Some licences restrict what the model's outputs may be used for, or list forbidden uses that your product must then enforce on its own users.
- **Law.** Whether model weights are protected by copyright at all is legally unsettled in many countries; licences may also work as contracts. In the EU, the AI Act (Regulation (EU) 2024/1689, Article 53) lightens some documentation duties for general-purpose models released under a free and open-source licence with public weights, but not the duty to have a copyright policy and publish a summary of training content, and not for models with systemic risk.

None of this is legal advice; real products need a lawyer's review. But engineers who track licences from the first day avoid painful rewrites later.

## How to check a model's licence

1. **Find the original publisher.** Trace a file back to the organisation that trained the base model, through every fine-tune and conversion. Model cards on Hugging Face often list a `base_model`.
2. **Read the licence file itself**, not just a tag. Metadata tags can be wrong or vague ("other", "unknown").
3. **Read any linked policy** (acceptable-use or prohibited-use policy), since it is part of the terms.
4. **Check the data.** Which datasets were used for pre-training and fine-tuning, and under what terms? Are they documented, as with Dolma or RefinedWeb, or secret?
5. **Check the version and date.** Licences change (Falcon-40B and Dolma both changed). Record which version you accepted and when.
6. **Record it.** Keep a list of every model, dataset and library in your product with its licence, source address and file hash, and ship the required notices with the app.

## Worked examples

**Example 1: classifying models on the openness gradient.**

| Model | Weights licence | Data | Classification |
|---|---|---|---|
| OLMo 2 7B | Apache 2.0 | Released, ODC-BY | Fully open |
| Pythia 1B | Apache 2.0 | The Pile, released but mixed rights | Fully open, with data-rights caveats |
| Falcon-7B | Apache 2.0 | RefinedWeb extract released, ODC-By | Open weights and partly open data |
| Qwen3-4B | Apache 2.0 | Not released | Open weights, permissive |
| Llama 3.2 1B | Llama community licence | Not released | Open weights, restrictive |

Reasoning: start from the licence (does it allow any purpose?), then ask whether data and code are published. Only the first two give a researcher everything needed to study training from start to finish.

**Example 2: a licence chain for an app.**

A developer finds a GGUF file of a small assistant model, uploaded by an individual, marked "Apache 2.0". The card says it is a fine-tune of a Llama model on a dataset licensed CC BY-NC.

1. Base model: Llama, so the Llama community licence applies to the derivative, not Apache 2.0. The uploader's tag is wrong.
2. Fine-tuning data: CC BY-NC, which forbids commercial use; the model's commercial status is at best doubtful.
3. Conclusion: unsuitable for a product meant to be sold.
4. Alternative: a Qwen3 model (Apache 2.0) fine-tuned on data under CC0, CC BY or ODC-By, keeping the attribution notices, with the base weights downloaded from the publisher's own page and their hash recorded.

**Example 3: what shipping a model on a phone involves.**

Qwen3-4B has about 4,022.5 million parameters. Storing them takes:
1. At 16 bits (2 bytes) each: 4.0225 × 10^9 × 2 = 8.045 × 10^9 bytes, about 8.0 GB.
2. At 8 bits: about 4.0 GB.
3. At 4 bits (half a byte): 4.0225 × 10^9 × 0.5 ≈ 2.01 × 10^9 bytes, about 2.0 GB (1.87 GiB). Real 4-bit formats store extra scaling numbers, so files are somewhat larger.

Whatever the size, the app is redistributing the weights, so the Apache 2.0 licence text and notices must travel with it.

## Common mistakes

- Treating "open weights" as "open source".
- Trusting a repository's licence tag without reading the licence and tracing the base model.
- Assuming a whole model family shares one licence.
- Forgetting that training and fine-tuning data have licences too.
- Using non-commercial data or models in a product that might later be sold.
- Assuming that because data was public on the web, it is free to reuse.

## Key terms

- **Open weights**: model parameters that can be downloaded, whatever the licence.
- **Fully open model**: weights, code and training data (or full data information) released under open terms.
- **Open Source AI Definition**: the OSI's 2024 standard requiring freedom to use, study, modify and share, with data information, code and parameters.
- **Data information**: documentation detailed enough to rebuild a substantially equivalent dataset.
- **Permissive licence**: a licence such as Apache 2.0 or MIT allowing commercial use and modification with few conditions.
- **Acceptable-use policy**: a list of forbidden uses attached to a licence.
- **Derivative**: a model made by fine-tuning, merging or converting another model; it normally inherits the base licence.
- **ODC-By**: an attribution licence for databases, used by Dolma, RefinedWeb and FineWeb.

## Check yourself

1. Name four components of a model that might or might not be released.
Answer: For example weights, inference code, training code, training data, data documentation, checkpoints, evaluations and the licence.

2. What three elements does the Open Source AI Definition require in the preferred form for modification?
Answer: Data information, code and parameters.

3. Why is a licence that forbids use by very large companies not open source in the OSI sense?
Answer: Open source requires freedom to use for any purpose without discrimination against persons, groups or fields of use.

4. What makes Pythia especially useful for research?
Answer: Sixteen models of different sizes trained on the same data in the same order, with 154 checkpoints each, so researchers can study how behaviours develop with scale and training.

5. Falcon-40B and Dolma both changed licence. What lesson follows?
Answer: Licences change over time, so record which version you accepted and recheck before each release.

6. A GGUF file tagged "MIT" is a conversion of a Gemma model. Which terms apply?
Answer: The Gemma Terms of Use of the base model, including its prohibited-use policy; the tag is misleading.

7. Why can a permissively licensed model still be only "open weights"?
Answer: The licence covers the weights; if training data and code are not released, the model cannot be fully studied or reproduced.

## Sources and further reading

- [arXiv preprints](https://arxiv.org): "OLMo: Accelerating the Science of Language Models" (Groeneveld and others, 2024); "Dolma: an Open Corpus of Three Trillion Tokens for Language Model Pretraining Research" (Soldaini and others, 2024); "Pythia" (Biderman and others, 2023); "The Pile: An 800GB Dataset of Diverse Text for Language Modeling" (Gao and others, 2020); "The RefinedWeb Dataset for Falcon LLM" (Penedo and others, 2023); "The FineWeb Datasets" (Penedo and others, 2024); "The Model Openness Framework" (White and others, 2024); "Qwen3 Technical Report" (2025).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Open-source artificial intelligence", "Open Source Initiative", "Apache License" and "Creative Commons license".
- [EUR-Lex (EU law)](https://eur-lex.europa.eu): Regulation (EU) 2024/1689 (the AI Act), Article 53 and the recitals on free and open-source models.
