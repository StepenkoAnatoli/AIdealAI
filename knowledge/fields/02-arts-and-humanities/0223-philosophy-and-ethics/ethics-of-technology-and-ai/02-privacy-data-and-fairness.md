---
title: Privacy, data and fairness
subject: 0223/ethics-of-technology-and-ai
order: 2
levels: [6, 7]
sources: [eur-lex, wikipedia-en]
further_reading: [sep, iep, arxiv]
---
# Privacy, data and fairness

Lesson 1 named privacy and fairness as duties of an AI assistant. This lesson asks what they mean. It compares theories of privacy, especially Helen Nissenbaum's contextual integrity; outlines the data protection principles of the EU's General Data Protection Regulation (GDPR); examines why consent so often fails in practice; looks at surveillance as a social and philosophical problem; and then turns to fairness in algorithmic decisions, including the mathematical results showing that popular fairness definitions cannot all hold at once. It ends with what on-device AI does, and does not, solve. These questions matter because AI systems are built from data about people and increasingly make decisions about them.

## What is privacy? Four families of theory

Philosophers and lawyers have offered several answers, and each captures something real.

- **Privacy as being let alone.** In 1890 Samuel Warren and Louis Brandeis argued in the Harvard Law Review that new technology (instant photography and the popular press) called for a legal right to be left alone. Privacy here is a zone of seclusion protected from intrusion.
- **Privacy as control over information.** Alan Westin's *Privacy and Freedom* (1967) defined privacy as the claim of individuals and groups to decide for themselves when, how and how far information about them is shared. This idea shaped "notice and choice" laws: tell people what you collect, and let them decide.
- **Privacy as limited access or secrecy.** Some theorists say privacy is about how accessible a person is to others: through information, attention and physical closeness.
- **Privacy as a cluster of problems.** Daniel Solove's "A Taxonomy of Privacy" (2006) argued that no single definition works, and instead grouped related harms under information collection, processing (such as aggregation and secondary use), dissemination and invasion.

Each family has weaknesses. The control view struggles when nobody can realistically control data flows. The secrecy view implies that public information cannot raise privacy concerns, yet someone who compiles a person's public posts into a timetable of their movements clearly violates something.

## Contextual integrity

Helen Nissenbaum's theory of **contextual integrity**, set out in "Privacy as Contextual Integrity" (Washington Law Review, 2004) and the book *Privacy in Context* (2010), answers these puzzles. Its central claim: privacy is not secrecy or control but **appropriate flow of information**, where "appropriate" is judged against the norms of the social context in which the information was shared.

A flow has five parameters:

| Parameter | Question |
|---|---|
| Sender | who passes the information on? |
| Recipient | who receives it? |
| Subject | whom is it about? |
| Information type | what kind of information is it? |
| Transmission principle | under what condition does it flow (confidentiality, consent, sale, legal duty, reciprocity)? |

Contexts such as healthcare, friendship and education carry norms. Medical information flowing from patient to doctor under confidentiality fits healthcare norms; the same information sold by a health app to an advertiser violates them, though the patient "shared" it.

The theory explains why aggregation can harm (it moves information into new contexts) and why "it's public anyway" is no full defence. It also gives a method: describe the new flow by all five parameters, find the context's norms, and ask whether the change serves the context's own purposes and wider moral values. Critics say norms can be vague, contested or themselves unjust, and that choosing which context a new technology belongs to is often the hard part. Nissenbaum's reply is that evaluation is a second step: norms are tested, not merely obeyed.

## Data protection: the GDPR in outline

Privacy is a broad moral idea; **data protection** is the body of law that governs processing of personal data. The EU's General Data Protection Regulation (Regulation (EU) 2016/679, applied since 25 May 2018) is the most influential example, and many countries have adopted laws modelled on it. Its key parts:

**Scope.** "Personal data" is any information relating to an identified or identifiable living person; "processing" covers almost anything done with it.

**Principles (Article 5).**
1. Lawfulness, fairness and transparency.
2. Purpose limitation: collected for specified, explicit and legitimate purposes, not reused incompatibly.
3. Data minimisation: adequate, relevant and limited to what is necessary.
4. Accuracy: kept correct and up to date.
5. Storage limitation: kept in identifiable form no longer than needed.
6. Integrity and confidentiality: protected by appropriate security.
7. Accountability (Article 5(2)): the controller must be able to demonstrate compliance.

**Lawful bases (Article 6).** Processing is lawful only on one of six bases: consent, performance of a contract, a legal obligation, vital interests, a task in the public interest, or the legitimate interests of the controller (balanced against the person's rights). Consent is only one option, and often not the right one.

**Special categories (Article 9).** Sensitive data, such as health, religious beliefs, political opinions, ethnic origin, sexual orientation and biometric data used for identification, may be processed only under specific exceptions.

**Rights.** Among them: access (Article 15), rectification (16), erasure (17), restriction (18), portability (20), objection (21), and the right not to be subject to a decision based solely on automated processing that has legal or similarly significant effects, with certain exceptions and safeguards (22).

**Design duties.** Data protection by design and by default (Article 25) and data protection impact assessments for high-risk processing (Article 35). Serious infringements can be fined up to 20 million euros or 4 percent of worldwide annual turnover, whichever is higher (Article 83).

The GDPR combines several theories: control (rights, consent), minimisation (limited access) and purpose limitation (close to contextual integrity). Supporters credit it with raising global standards; critics point to compliance costs for small firms, "consent fatigue" from cookie banners and uneven enforcement.

## Consent and its limits

Under the GDPR (Article 4(11)), valid consent must be freely given, specific, informed and unambiguous, by a clear affirmative action, and withdrawing it must be as easy as giving it (Article 7(3)). Consent can make permissible what would otherwise be a wrong, but in practice it faces serious problems:

- **Reading costs.** Aleecia McDonald and Lorrie Faith Cranor (2008) estimated that reading the privacy policies of every website an average American visits would take roughly 200 to 250 hours a year. Nobody does it.
- **Take it or leave it.** Refusing may mean losing a service everyone else uses.
- **Unknowable future uses.** Nobody can meaningfully agree to inferences not yet invented, such as predicting health from shopping.
- **Externalities.** Data is relational: uploading your contacts or genome reveals people who never agreed.
- **Design manipulation.** Colour, placement and friction steer people towards "Accept all".

Responses include protective defaults, purpose limits that apply regardless of consent, regulators' oversight and designs that need less data. Contextual integrity suggests judging flows by context norms rather than by a click.

## Surveillance

Surveillance is the systematic watching of people to influence or manage them. Jeremy Bentham designed the **panopticon** (1791), a prison in which inmates could always be watched without knowing when. Michel Foucault's *Discipline and Punish* (1975) used it as a symbol of modern power: people who might be watched learn to watch themselves. Digital technology makes observation cheap, continuous and searchable.

Scholars distinguish **state surveillance** (security and policing, raising questions of proportionality, oversight and chilling effects on speech), **commercial surveillance** (tracking for advertising; Shoshana Zuboff's *The Age of Surveillance Capitalism*, 2019, argues firms extract behavioural data to predict and shape behaviour, while critics reply that targeted advertising is less effective than claimed and free services have real value) and **lateral surveillance** (people watching one another, such as partners checking phones).

Why care if you have "nothing to hide"? Because the harms go beyond exposing wrongdoing: power imbalance, discrimination from inferences, loss of freedom to experiment and change, and later misuse. Defenders of some surveillance point to preventing serious crime and fraud, and say the real question is oversight and proportionality.

Machine learning adds risks. Removing names is often not enough: Latanya Sweeney showed around 2000 that ZIP code, birth date and sex identify most Americans uniquely, and Narayanan and Shmatikov (2006) re-identified people in an "anonymous" movie-rating dataset. Models can leak too, through **membership inference** or by reproducing memorised personal details. Defences include **differential privacy** (calibrated random noise so that one person's data barely changes results; Dwork, McSherry, Nissim and Smith, 2006; used in the 2020 US Census) and **federated learning** (training across devices while raw data stays on each).

## Fairness in algorithmic decisions

The computer science lesson on AI safety introduced group fairness measures; here we ask why choosing among them is a philosophical problem. Let Y be the true outcome, R a model's decision (such as "high risk") and A group membership. Common criteria:

| Criterion | Requirement | Intuition |
|---|---|---|
| Demographic (statistical) parity | P(R=1 given A=a) equal for all groups | equal outcomes |
| Equalised odds | equal true positive and false positive rates across groups | equal error burdens |
| Equal opportunity | equal true positive rates only | qualified people treated alike |
| Predictive parity / calibration | P(Y=1 given R=1, A=a) equal; or scores mean the same in each group | a label means the same thing for everyone |
| Individual fairness | similar individuals treated similarly (Dwork and others, 2012) | treat like cases alike |

**Why they conflict.** Alexandra Chouldechova (2017) showed, for a binary label, that

`FPR = p / (1 - p) × (1 - PPV) / PPV × (1 - FNR)`

where p is the group's base rate (prevalence), PPV the positive predictive value and FNR the false negative rate. If two groups have different base rates p and the tool has equal PPV and equal FNR in both, then the false positive rates must differ. Jon Kleinberg, Sendhil Mullainathan and Manish Raghavan (2016) proved a related result for risk scores: calibration within groups and balance of error for positive and negative classes cannot all hold, except when prediction is perfect or base rates are equal. These are **impossibility results**: no clever algorithm escapes them.

So "is this algorithm fair?" has no single technical answer. Each criterion expresses a moral view:

- Calibration: a risk label should mean the same for everyone.
- Equal error rates: the burdens of mistakes (wrongful detention, a wrongly refused loan) should not fall mainly on one group.
- Demographic parity: historical injustice shaped the base rates themselves, so equal outcomes are a corrective.

Sam Corbett-Davies and colleagues (2017) argued that a single threshold on accurate risk, holding everyone to the same standard, often best serves safety and one important sense of equality, whereas forcing error-rate parity can mean different thresholds by race. Critics reply that "accurate risk" may rest on biased measurements (arrests are not offences), so calibrating to it launders past discrimination. Deborah Hellman's Stanford Encyclopedia entry "Algorithmic Fairness" links these debates to older theories of what makes discrimination wrong. Choosing a criterion is a normative and often legal decision in which affected communities deserve a say.

## On-device AI and privacy

An assistant that runs entirely on a phone, such as Aidal, changes the privacy picture in useful ways.

What it improves:
- **Fewer flows.** Conversations need not travel to a server, so there is no provider copy to breach or repurpose; the recipient set stays small.
- **Minimisation by architecture.** Data that is never collected cannot be misused; this is stronger than a promise not to misuse it.

What it does not solve:
- **Local storage still needs protection**: device encryption, app sandboxing, care with backups that sync to the cloud.
- **Training data** may contain personal information that a model memorised.
- **Other people's information**: users talk about friends and family, so lesson 1's duty not to help expose others still applies.
- **Fairness**: a private model can still be biased, and checking for bias needs group data, which is itself sensitive.
- **Telemetry and updates** can reintroduce flows; they should be optional, minimal and transparent.

## Worked examples

**Example 1: contextual integrity analysis.** A school's learning app records how long each pupil takes on each question. The company proposes selling aggregated "learning profiles" to insurers.

1. Original flow: sender = pupil (via app), recipient = teacher and school, subject = pupil, type = learning performance, principle = to support education.
2. New flow: sender = company, recipient = insurers, same subject and type, principle = sale.
3. Education norms: information flows to support learning, under a duty of care to children.
4. The new flow changes recipient and transmission principle and serves no educational purpose. It violates contextual integrity, and under the GDPR it would conflict with purpose limitation.

**Example 2: the impossibility in numbers.** A tool flags people as high risk. Group A: 1,000 people, base rate 0.5 (500 positives). Group B: 1,000 people, base rate 0.2 (200 positives). The tool has the same true positive rate (0.7) and the same PPV (0.7) in both groups.

| | Positives | TP | FN | FP | TN | FPR |
|---|---|---|---|---|---|---|
| A | 500 | 350 | 150 | 150 | 350 | 150/500 = 0.30 |
| B | 200 | 140 | 60 | 60 | 740 | 60/800 = 0.075 |

Steps: TP = 0.7 × positives. Since PPV = TP/(TP + FP) = 0.7, FP = TP × 0.3/0.7, so 150 in A and 60 in B. Check with the formula: for A, 0.5/0.5 × 0.3/0.7 × 0.7 = 0.30; for B, 0.2/0.8 × 0.3/0.7 × 0.7 = 0.075. A flagged negative person in group A is four times as likely to be wrongly flagged. Equalising FPR would require giving up equal PPV or equal TPR.

**Example 3: differential privacy.** A clinic publishes the number of patients with a condition. Adding or removing one person changes the count by at most 1 (sensitivity 1). The Laplace mechanism adds noise with scale b = sensitivity / ε. With ε = 0.5, b = 2. The standard deviation is √2 × 2 ≈ 2.83, and the probability the noise exceeds 5 in size is e^(−5/2) ≈ 0.082. The guarantee: whether or not you are in the data, the probability of any output changes by a factor of at most e^0.5 ≈ 1.65. Smaller ε means stronger privacy and noisier answers.

## Common mistakes

- Equating privacy with secrecy, so that "public" information seems fair game.
- Treating consent as the only lawful basis under the GDPR, or as automatically sufficient.
- Assuming removing names anonymises data.
- Asking "is this algorithm fair?" as if one metric settled it.
- Thinking the impossibility results are a flaw of particular algorithms rather than a mathematical fact about the criteria.
- Assuming on-device AI is automatically private and fair.

## Key terms

- **Contextual integrity**: Nissenbaum's theory that privacy means information flows matching the norms of their context.
- **Personal data**: information relating to an identified or identifiable living person (GDPR).
- **Purpose limitation**: data collected for one specified purpose should not be reused for incompatible ones.
- **Lawful basis**: one of the six legal grounds for processing under GDPR Article 6.
- **Differential privacy**: a mathematical guarantee that outputs change little whether or not any one person's data is included.
- **Calibration**: a score means the same probability of the outcome in every group.
- **Equalised odds**: equal true and false positive rates across groups.
- **Impossibility result**: a proof that certain fairness criteria cannot all be satisfied together when base rates differ.

## Check yourself

1. Name the five parameters of an information flow in contextual integrity.
Answer: Sender, recipient, subject, information type and transmission principle.

2. Why can aggregating public information still violate privacy on Nissenbaum's view?
Answer: Because it moves information into new contexts and recipients whose norms it violates, even if each piece was publicly available.

3. List the seven principles of GDPR Article 5.
Answer: Lawfulness, fairness and transparency; purpose limitation; data minimisation; accuracy; storage limitation; integrity and confidentiality; accountability.

4. Give three reasons consent often fails as a privacy protection.
Answer: Any three of: policies take too long to read; take-it-or-leave-it services; unforeseeable future uses; data about others; manipulative interface design.

5. A tool is equally calibrated for two groups with different base rates. What can you conclude about error rates?
Answer: Unless prediction is perfect, it cannot also have equal false positive and false negative rates in both groups.

6. Which moral view does equalised odds express, and which does calibration express?
Answer: Equalised odds: the burdens of errors should be shared equally. Calibration: a label should mean the same for everyone.

7. Name two privacy benefits and two remaining risks of on-device AI.
Answer: Benefits: no server copy to breach or repurpose; minimisation by design. Risks: local storage and backups; memorised training data; bias; telemetry; information about third parties.

8. In the Laplace mechanism, what happens to noise when ε is halved?
Answer: The noise scale b = sensitivity/ε doubles, giving stronger privacy but less accurate answers.

## Sources and further reading

- [Stanford Encyclopedia of Philosophy](https://plato.stanford.edu): entries "Privacy", "Algorithmic Fairness" and "Ethics of Artificial Intelligence and Robotics".
- [EUR-Lex (EU law)](https://eur-lex.europa.eu): the full text of the GDPR, Regulation (EU) 2016/679, especially Articles 4 to 9, 15 to 22, 25 and 35.
- [arXiv preprints](https://arxiv.org): "Fairness Through Awareness" (Dwork and others, 2011); "Inherent Trade-Offs in the Fair Determination of Risk Scores" (Kleinberg, Mullainathan, Raghavan, 2016); "Fair prediction with disparate impact" (Chouldechova, 2017); "Algorithmic decision making and the cost of fairness" (Corbett-Davies and others, 2017); "How To Break Anonymity of the Netflix Prize Dataset" (Narayanan, Shmatikov, 2006); "Extracting Training Data from Large Language Models" (Carlini and others, 2020).
- [Internet Encyclopedia of Philosophy](https://iep.utm.edu): entries "Ethics of Artificial Intelligence" and "Philosophy of Technology", for wider context on bias, privacy and how technologies shape social life.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Contextual integrity", "General Data Protection Regulation", "Differential privacy" and "Fairness (machine learning)".
