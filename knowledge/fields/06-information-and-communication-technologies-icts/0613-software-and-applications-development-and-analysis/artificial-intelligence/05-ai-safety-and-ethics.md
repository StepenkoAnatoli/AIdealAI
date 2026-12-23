---
title: AI safety and ethics
subject: 0613/artificial-intelligence
order: 5
levels: [3, 6, 7]
sources: [eur-lex, wikipedia-en]
further_reading: [sep, artint-3e, arxiv]
---
# AI safety and ethics

AI systems now help decide who gets a job interview and answer medical questions; when they go wrong, real people are affected. This lesson looks at the main problems (bias, made-up answers, privacy, misuse), at the research fields that try to keep AI systems doing what we intend (alignment, interpretability and evaluation), and at how laws such as the European Union's AI Act regulate AI. It ends with the main views on how serious the risks from AI are, described as their own supporters and critics would describe them.

## Bias and fairness

A model learns patterns from data (lesson 2). If the data reflects unequal treatment, missing groups or careless labels, the model learns that too, and applies it at scale. Common sources:

- **Unrepresentative data**: some groups are rare in the training set, so the model is less accurate for them.
- **Historical bias**: the labels record past human decisions that were themselves unfair (for example past hiring choices).
- **Proxy features**: a seemingly neutral feature, such as postcode, stands in for a protected one, such as ethnicity.
- **Measurement bias**: the thing measured is not the thing wanted, such as using arrests as a stand-in for crimes committed.

A well-known study, "Gender Shades" (Joy Buolamwini and Timnit Gebru, 2018), tested three commercial systems that classify the gender of faces. Error rates were at most 0.8 percent for lighter-skinned men but ranged up to 34.7 percent for darker-skinned women. The study helped make testing by subgroup standard practice.

What would "fair" mean? There are several mathematical definitions, and they can conflict:
- **Demographic parity**: each group receives positive decisions at the same rate.
- **Equal opportunity / equalised odds**: true positive rates (and, for equalised odds, false positive rates too) are the same across groups.
- **Calibration**: a score of, say, 70 percent means a 70 percent chance of the outcome, whichever group a person is in.

Researchers showed in 2016 and 2017 that when the real base rates differ between groups, an imperfect classifier cannot satisfy calibration and equal error rates at the same time. In a real dispute in 2016, ProPublica reported that a criminal-risk tool (COMPAS) wrongly labelled Black defendants "high risk" more often than white defendants; the tool's maker replied that its scores were equally calibrated for both groups. Both can be true at once. Choosing which kind of fairness matters most is an ethical and legal decision, not only a technical one.

Practical steps: measure performance for each group, document the data's origin and limits, involve the people affected, and let a human review and overturn important decisions.

## Hallucination and reliability

Language models sometimes state false things fluently and confidently: invented quotations, wrong dates, papers that do not exist. This is called **hallucination** (some prefer "confabulation"). It follows from how the models work (lesson 4): they are trained to produce likely-looking text, not to check facts, and have no built-in sense of which "memories" are reliable. Small models, like those that run on phones, know fewer facts and hallucinate more often on detailed questions.

Ways to reduce the problem:
- **Retrieval-augmented generation (RAG)**: give the model trusted passages and ask it to answer from them and cite them.
- **Tools**: let the model call a calculator, a search engine or a database instead of guessing.
- **Abstaining**: train and prompt the model to say "I don't know" when unsure, and reward that in evaluation (see worked example 2).
- **Verification**: check important claims against sources; for code, run the tests.

Treat model output as a fluent but unreliable first draft, to be checked whenever the stakes are real (health, law, money, safety).

## Privacy and security

AI raises privacy questions at two points:
- **Training data** may include personal information; large models can occasionally reproduce training passages word for word (**memorisation**).
- **User input**: what people type into a cloud assistant is sent to, and often stored by, the provider. Running a model **on the device**, as Aidal does, keeps conversations on the phone, though the app must still protect stored data.

In the EU the **General Data Protection Regulation** (GDPR, Regulation (EU) 2016/679, applied since 25 May 2018) governs personal data, including rights around decisions based solely on automated processing.

AI systems also have new security weaknesses. **Prompt injection** hides instructions inside content a model reads (a web page, an email) hoping the model obeys them, for example by leaking data. **Jailbreaks** are prompts crafted to get around safety training; **data poisoning** plants bad examples in training data. Defences include treating everything a model reads as data rather than commands, requiring human confirmation for risky actions, and adversarial testing.

## Misuse

The same abilities that help people can be used to harm them. Commonly discussed risks:
- **Deepfakes**: realistic fake images, audio or video of real people, used for fraud, harassment or political deception.
- **Scams, disinformation and cyber attacks** made cheaper and more scalable.
- **Dangerous knowledge**: concern that advanced models could help someone cause mass harm, for example with biological or chemical weapons; developers test for such capabilities before release.

Most AI capabilities are **dual-use**: code generation helps defenders and attackers alike. Safeguards include refusal training, monitoring, labelling AI-generated content, controlled access to the most capable models, and laws against specific harmful uses.

## Alignment and interpretability

**Alignment** is the problem of making AI systems pursue the goals their designers and users actually intend. It is harder than it sounds because we can only specify goals indirectly, through training data, rewards or instructions:

- **Specification gaming / reward hacking**: the system finds a way to score well that misses the point. A widely cited example is a boat-racing game agent that learned to circle endlessly collecting bonus points instead of finishing the race.
- **Sycophancy**: a model trained on human approval (RLHF, lesson 4) may learn to tell people what they want to hear.
- **Generalisation**: good behaviour in testing may not carry over to unfamiliar situations.

Current methods include preference training such as RLHF, written principles a model is trained to follow, red-teaming, and human control of high-stakes actions. Researchers disagree about how well these will scale to much more capable systems.

**Interpretability** tries to understand what happens inside a model, from **feature attribution** (which inputs most affected this output?) and **probing** (can a simple classifier read a concept from a layer's activations?) to **mechanistic interpretability**, which reverse-engineers the algorithms ("circuits") a network has learned. It could help detect hidden problems such as deception or bias, but today explains only small parts of large models. Attention weights (lesson 4) alone are not a reliable explanation of an answer.

## Evaluation

You cannot manage what you cannot measure. AI evaluation uses:
- **Benchmarks**: fixed test sets for knowledge, reasoning, coding or safety; cheap and comparable, but models can be over-tuned to them, and test questions can leak into training data (**contamination**).
- **Human evaluation**: people compare or rate outputs; slower, but closer to real use.
- **Red-teaming**: experts deliberately try to make the system fail or misbehave.
- **Dangerous-capability evaluations** and **monitoring after release**, which catches failures no test anticipated.

**Goodhart's law** warns that when a measure becomes a target, it stops being a good measure. Good evaluation reports uncertainty, uses unseen data and checks different groups and conditions.

## Laws and governance

**The EU AI Act** (Regulation (EU) 2024/1689) is the most comprehensive AI law so far. It was published on 12 July 2024 and entered into force on 1 August 2024, with obligations phased in. It sorts AI uses by risk:

| Category | Examples | What applies |
|---|---|---|
| Prohibited practices | Social scoring; manipulative techniques that cause significant harm; emotion recognition in workplaces and schools (except for medical or safety reasons); untargeted scraping of facial images to build recognition databases; most real-time remote biometric identification in public spaces by police (narrow exceptions) | Banned since 2 February 2025 |
| High-risk systems | Safety components of regulated products (Annex I, e.g. medical devices); listed uses (Annex III) such as recruitment, credit scoring, education and access to public services | Risk management, data quality, documentation, human oversight, accuracy and robustness, registration |
| Transparency obligations (Article 50) | Chatbots; AI-generated or manipulated content such as deepfakes | Tell people they are dealing with AI; label or mark synthetic content |
| Minimal risk | Spam filters, AI in video games | No specific duties beyond general ones such as staff AI literacy (Article 4) |

**General-purpose AI models** (such as large language models) have their own rules, applying since 2 August 2025: technical documentation, a copyright policy and a summary of training content. Models trained with more than 10^25 floating-point operations are presumed to pose "systemic risk" and face extra duties such as evaluations and incident reporting. Fines reach up to €35 million or 7 percent of worldwide annual turnover, whichever is higher, for prohibited practices.

The timetable was amended in 2026 by the "Digital Omnibus on AI" (Regulation (EU) 2026/1744). Under it, the high-risk rules for Annex III uses apply from 2 December 2027 and those for Annex I products from 2 August 2028; a new ban on AI systems that generate child sexual abuse material or non-consensual intimate images was added; and transparency obligations under Article 50 apply from 2 August 2026, with a grace period to 2 December 2026 for marking synthetic content from systems already on the market. Laws change, so always check the current text on EUR-Lex.

**Elsewhere**: the Council of Europe opened its Framework Convention on Artificial Intelligence and Human Rights, Democracy and the Rule of Law for signature on 5 September 2024, described as the first legally binding international treaty on AI. The United States has no single federal AI law; a 2023 executive order on AI safety (Executive Order 14110) was revoked on 20 January 2025, and policy has shifted towards promoting AI development, while several states have passed their own laws. China has issued specific rules for recommendation algorithms, deepfakes and generative AI services. International summits, starting at Bletchley Park in November 2023, have produced shared declarations but few binding commitments.

## Different views on AI risk

People who study AI disagree sharply about how large and how urgent its risks are. The main positions, in their own terms:

- **Catastrophic-risk concern.** Supporters argue that AI systems may become more capable than humans at many tasks within decades or sooner, that we do not yet know how to reliably align or control such systems, and that the consequences of failure could be irreversible, even threatening humanity's survival. In May 2023 many researchers and industry leaders signed a one-sentence statement that reducing the risk of extinction from AI should be a global priority. Critics reply that these scenarios are speculative, that they can distract attention and money from harms happening now, and that warnings from large AI companies may also serve those companies' interests by encouraging rules that suit established players.
- **Present-harms focus** (the AI ethics or responsible-AI view). Supporters stress documented problems: biased decisions, surveillance, exploitation of data workers, misinformation, environmental costs of large data centres and concentration of power in a few firms. They argue these deserve priority and that accountability, transparency and the rights of affected people are the core issues. Critics reply that this view may underestimate how fast capabilities are growing and the possibility of rarer but much larger harms.
- **Optimism and acceleration.** Supporters emphasise large benefits (faster science and medicine, education, productivity, accessibility) and argue that slowing AI has real costs, that past technologies were made safe through use and iteration, and that heavy regulation entrenches big companies. Critics reply that market competition rewards speed over safety and that some mistakes cannot be corrected after the fact.
- **The open-model debate** cuts across these camps. Advocates of openly released model weights value independent scrutiny, research access, competition and privacy (on-device assistants depend on open models). Opponents worry that open weights let anyone remove safety training, and favour controlled access to the most capable models.

Many people hold a mixture of these views; caring about present bias and about long-term control is not contradictory.

## Worked examples

**Example 1: measuring fairness for two groups.**

A loan model is tested on 100 applicants from group A and 100 from group B. "Positive" means the person would repay.

| | TP | FN | FP | TN |
|---|---|---|---|---|
| Group A | 40 | 10 | 5 | 45 |
| Group B | 12 | 8 | 16 | 64 |

1. Approval (selection) rate = (TP + FP)/100: A = 45/100 = 0.45; B = 28/100 = 0.28. Demographic parity is not met.
2. True positive rate = TP/(TP + FN): A = 40/50 = 0.80; B = 12/20 = 0.60. Repayers in group B are approved less often, so equal opportunity fails.
3. False positive rate = FP/(FP + TN): A = 5/50 = 0.10; B = 16/80 = 0.20.
4. Precision = TP/(TP + FP): A = 40/45 ≈ 0.89; B = 12/28 ≈ 0.43.
5. Accuracy: A = 85/100 = 0.85; B = 76/100 = 0.76.

The model is worse for group B on every measure. Base rates also differ (50 percent repayers in A, 20 percent in B), so even an improved model could not equalise every fairness measure at once; choosing which matters is a policy decision.

**Example 2: scoring hallucinations.**

Two assistants answer 200 factual questions.
- Model X answers all 200: 150 right, 50 wrong.
- Model Y answers 160 and says "I don't know" to 40: 140 right, 20 wrong.

1. Plain accuracy (right / 200): X = 0.75, Y = 0.70. X looks better.
2. Accuracy when it answers: X = 150/200 = 0.75; Y = 140/160 = 0.875.
3. Score +1 for right, −1 for wrong, 0 for abstaining: X = 150 − 50 = 100; Y = 140 − 20 = 120.
4. If a wrong answer costs twice as much (−2): X = 150 − 100 = 50; Y = 140 − 40 = 100.

Plain accuracy rewards guessing; a rule that penalises confident errors favours the model that knows when to stay silent.

## Common mistakes

- Thinking one fairness number settles the question; different definitions can conflict.
- Trusting fluent output. Confidence of tone is not evidence of accuracy.
- Believing removing a protected attribute removes bias; proxies can carry the same information.
- Describing the EU AI Act as banning AI or as applying fully from 2024. It regulates by risk, with obligations phased in, mostly between 2025 and 2028.
- Caricaturing the other side of the AI-risk debate.

## Key terms

- **Algorithmic bias**: systematic, unfair differences in how a system treats groups of people.
- **Demographic parity**: equal rates of positive decisions across groups.
- **Equalised odds**: equal true positive and false positive rates across groups.
- **Calibration**: predicted probabilities match observed frequencies in every group.
- **Hallucination**: fluent but false or unsupported model output.
- **Prompt injection**: hiding instructions in content an AI system reads so that it follows them.
- **Alignment**: making AI systems pursue the goals humans actually intend.
- **Reward hacking**: scoring well on the stated objective in an unintended way.
- **Interpretability**: methods for understanding how a model reaches its outputs.
- **High-risk AI system (EU AI Act)**: an AI system in a regulated product or a listed sensitive use, subject to strict requirements.

## Check yourself

1. Name two ways bias can enter a machine learning model.
Answer: For example, unrepresentative training data, historical bias in labels, proxy features or measurement bias.

2. Why can calibration and equal error rates conflict?
Answer: When base rates differ between groups, an imperfect classifier cannot in general satisfy both at once, as shown mathematically in 2016 and 2017.

3. Why do language models hallucinate?
Answer: They are trained to produce likely-looking text rather than to verify facts, and they have no reliable internal sense of which recalled facts are correct.

4. What is prompt injection, and name one defence?
Answer: Hiding instructions in content a model reads so it obeys them; defences include treating read content as data, limiting the model's permitted actions and requiring human confirmation.

5. In Example 2, why does Model Y score better when wrong answers are penalised?
Answer: It abstains on questions it would likely get wrong, so it makes fewer costly errors even though it answers fewer questions.

6. Since when have the EU AI Act's prohibitions applied, and when do the Annex III high-risk rules apply under the 2026 amendment?
Answer: Prohibitions since 2 February 2025; Annex III high-risk rules from 2 December 2027.

7. State one argument made by people focused on catastrophic AI risk and one criticism of that view.
Answer: Argument: we do not yet know how to reliably control systems more capable than us, and failure could be irreversible. Criticism: the scenarios are speculative and can distract from documented present harms.

8. What is reward hacking? Give an example.
Answer: Achieving a high score in an unintended way; for example, a game agent circling to collect bonus points instead of finishing the race.

## Sources and further reading

- [Stanford Encyclopedia of Philosophy](https://plato.stanford.edu): the entry "Ethics of Artificial Intelligence and Robotics" surveys bias, privacy, autonomy and long-term risk.
- [EUR-Lex (EU law)](https://eur-lex.europa.eu): the official texts of Regulation (EU) 2024/1689 (the AI Act), Regulation (EU) 2026/1744 (the Digital Omnibus on AI) and Regulation (EU) 2016/679 (GDPR).
- [arXiv preprints](https://arxiv.org): research papers on fairness definitions, hallucination, red-teaming and interpretability.
- [Poole and Mackworth, Artificial Intelligence: Foundations of Computational Agents, 3e](https://artint.info): the chapter on the social impact of AI.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Artificial Intelligence Act", "Algorithmic bias", "AI alignment" and "Hallucination (artificial intelligence)".
