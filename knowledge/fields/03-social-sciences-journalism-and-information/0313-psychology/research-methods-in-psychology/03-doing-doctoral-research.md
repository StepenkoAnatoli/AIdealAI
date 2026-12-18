---
title: Doing Doctoral Research in Psychology
subject: 0313/research-methods-in-psychology
order: 3
levels: [7, 8]
sources: [wikipedia-en, eur-lex, openintro-statistics, wikibooks]
---
# Doing Doctoral Research in Psychology

A doctorate is training in producing new, trustworthy knowledge, not just in knowing a field. This lesson follows a psychology research project from beginning to end: forming a question, reviewing what is known, planning in public with preregistration and registered reports, combining studies by meta-analysis, sharing data and code, getting ethical approval, writing and defending a thesis, and taking part in peer review. It assumes lessons 1 and 2 and describes practice in the mid-2020s, which varies between countries.

## Forming a research question

Most new doctoral students start with a **topic** ("social media and teenage wellbeing"). A topic is not a question. A good question says what will be compared or estimated, in whom, and why the answer would matter to a theory or to practice.

A widely used checklist from clinical research, **FINER**, asks whether a question is:

- **Feasible**: answerable with the participants, time, money and skills you have.
- **Interesting**: to you and to the people who will read the work.
- **Novel**: it adds something; replicating an important but untested finding counts.
- **Ethical**: without undue risk to participants.
- **Relevant**: to theory, practice or policy.

Useful questions often come from:

1. **Contradictions** in the literature: two well-designed studies disagree, and a moderator might explain why.
2. **Untested assumptions**: a widely used measure whose validity was never checked in your population.
3. **Weak evidence for a popular claim**: a finding resting on small samples that has never been replicated with adequate power.
4. **Formalisation**: a verbal theory that has never been turned into a model making precise predictions.
5. **New methods or data**: large open datasets, experience-sampling apps or new analysis methods that make an old question answerable.

A thesis usually frames one overarching question with sub-questions answered by linked studies. Questions normally narrow during the first year.

## Reviewing the literature

A literature review has three jobs: to show what is known, to show what is not known, and to justify why your study is the right next step.

There are several kinds:

| Type | Purpose | Method |
|---|---|---|
| Narrative review | Overview and argument | Selective reading guided by expertise |
| Scoping review | Map how much and what kind of research exists | Systematic search, no pooling of results |
| Systematic review | Answer a focused question from all relevant evidence | Pre-specified search, inclusion criteria, quality assessment |
| Meta-analysis | Estimate an average effect and its variation | Statistical pooling of results from a systematic review |

Systematic reviews follow the **PRISMA** reporting guideline, first published in 2009 and updated as PRISMA 2020 (published in the *BMJ* in 2021), whose checklist has 27 items. It asks authors to report the search strategy for each database, how many records were screened and excluded at each stage (usually shown as a flow diagram), and how the risk of bias in each study was judged.

Practical habits: search several databases with a documented search string; use reference-management software from day one; chase citations backwards and forwards; and ask of each paper what was measured, how large the sample was, whether the analysis was planned and whether it has been replicated.

## Preregistration and registered reports

**Preregistration** means publishing a time-stamped plan before collecting or seeing the data: hypotheses, design, sample size and its justification, exclusion rules, variables and the exact analysis. Public registries include the Open Science Framework and AsPredicted. Brian Nosek and colleagues' "The preregistration revolution" (*PNAS*, 2018) argued that its main value is separating **confirmatory** tests (predicted in advance) from **exploratory** analyses (suggested by the data). Both are legitimate; the problem is presenting the second as the first.

A **registered report** goes further. Peer review happens in two stages. At stage 1, reviewers judge the question and methods before data exist; if they approve, the journal gives "in-principle acceptance". At stage 2 the completed study is checked for whether it followed the plan, and it is published whatever the results. The journal *Cortex* launched the format in 2013 under the editor Chris Chambers, and by 2019 more than 200 journals offered it.

The evidence that this matters is striking. Anne Scheel, Mitchell Schijen and Daniël Lakens (2021) compared psychology papers testing hypotheses: 96% of standard reports found support for their first hypothesis, against 44% of registered reports. The gap suggests how much publication bias and flexible analysis shape the standard literature.

Criticisms deserve attention too. Many preregistrations are too vague to prevent flexibility; reviews find that deviations from the plan are common and often not reported; and some researchers worry that preregistration discourages exploration or does not suit qualitative research. The usual answer is that a preregistration is a plan, not a prison: deviate when there is good reason, and report every deviation transparently.

## Meta-analysis

Gene Glass coined the term **meta-analysis** in 1976, and Mary Lee Smith and Glass's meta-analysis of psychotherapy outcome studies (1977) was an early landmark. A meta-analysis converts each study's result into a common effect size, then combines them, giving more weight to more precise studies.

- **Inverse-variance weighting**: each study's weight is `w = 1 / v`, where `v` is the sampling variance of its effect size. For Cohen's d with group sizes n1 and n2, `v` is approximately `(n1 + n2) / (n1 * n2) + d^2 / (2 * (n1 + n2))`.
- **Fixed-effect model**: assumes one true effect; the pooled estimate is `sum(w * d) / sum(w)` with standard error `sqrt(1 / sum(w))`.
- **Random-effects model**: assumes true effects vary between studies, with between-study variance `tau^2`. Weights become `1 / (v + tau^2)`. This is usually more realistic in psychology, where samples, materials and settings differ.
- **Heterogeneity**: Cochran's Q tests whether results vary more than chance allows; **I squared**, `(Q - df) / Q`, estimates the share of observed variation due to real differences. I squared depends on study precision, so report tau as well.
- **Small-study effects and publication bias**: in a **funnel plot**, each study's effect is plotted against its precision. Asymmetry, with small studies showing larger effects, can signal publication bias, but it can also reflect real differences between small and large studies. Methods such as regression tests for asymmetry, trim-and-fill and selection models try to adjust, and they often disagree, so present several as a sensitivity analysis.

A meta-analysis of biased studies gives a precise biased answer. That is why large **multi-lab replications** are a useful complement. In Many Labs 2 (Richard Klein and colleagues, 2018), 28 published findings were each tested across about half of 125 samples totalling 15,305 participants from 36 countries and territories. Fifteen (54%) replicated at p < 0.05, and the median effect size was d = 0.15 in the replications against 0.60 in the originals. Variation between sites was generally small, which suggests failures were mostly not explained by differences between samples.

## Open data, code and collaboration

Sharing data and analysis code lets others check results and reuse data. Data should be **FAIR**: findable, accessible, interoperable and reusable, following principles published by Mark Wilkinson and colleagues in *Scientific Data* in 2016. In practice that means a trusted repository with a persistent identifier, a codebook explaining every variable, and analysis scripts that run from raw data to every number in the paper.

Errors are common when this is not done. Michèle Nuijten and colleagues (2016) found that about half of psychology papers with significance tests contained at least one p-value inconsistent with its reported test statistic. Running checks such as statcheck on your own manuscript, and having a co-author rerun your code from scratch, are cheap protections.

Openness has limits. Personal data are protected by law. In the European Union the General Data Protection Regulation (Regulation (EU) 2016/679), which has applied since 25 May 2018, requires a lawful basis for processing, data minimisation and strong protection for special categories such as health data. Truly anonymous data fall outside it, but removing names is often not enough to make data anonymous, especially with rich demographic detail. Plan sharing at the consent stage, so participants agree to it.

Large collaborations offer students experience and authorship: the Psychological Science Accelerator, described in 2018, already linked 346 laboratories in 53 countries.

## Research ethics boards

Before collecting data from people, researchers need approval from a research ethics committee (called an institutional review board, IRB, in the United States). Modern research ethics grew from responses to abuses: the Nuremberg Code (1947) after Nazi medical experiments, the World Medical Association's Declaration of Helsinki (1964) and, in the United States after the Tuskegee syphilis study, the Belmont Report (1979). Belmont set out three principles still used in ethics training:

- **Respect for persons**: informed, voluntary consent and extra protection for people with reduced autonomy.
- **Beneficence**: minimise harm and maximise benefit.
- **Justice**: share the burdens and benefits of research fairly.

In the United States, federally funded human research follows the Common Rule (45 CFR 46), revised with a general compliance date of 21 January 2019. Other countries have their own laws and national guidance, and psychological associations publish ethics codes.

An application usually describes the aims, recruitment, consent forms, risks and how they will be managed, data handling and debriefing. Doctoral researchers often meet harder cases: research with children, clinical groups or people in crisis; deception; online data that is public but was not posted for research; and studies that could reveal risk of harm, for which a plan must say what researchers will do (for example, giving information on local emergency services and support). Integrity is part of ethics. Diederik Stapel's fabrications, exposed in 2011, eventually led to 58 retractions; fraud of that scale is rare, but sloppy record-keeping is not.

## Writing and defending a thesis

Theses take two common forms. A **monograph** is a single book-length argument. A **thesis by publication** collects several papers, published or ready to submit, with an introduction and general discussion that tie them together. Read your university's regulations early.

The **defence** also varies. In the United Kingdom and many Commonwealth countries the usual form is a private oral examination (viva voce) with internal and external examiners. In the United States a committee usually examines the candidate, often after a public presentation. In the Netherlands, the Nordic countries and elsewhere, a public defence may follow approval of the written thesis. Common outcomes include a pass, a pass with minor or major corrections, or resubmission.

To prepare, know why you made each choice, know your limitations better than any examiner, and be ready to say what you would do differently.

Doctoral study can be stressful and isolating, and many students go through periods of low mood or anxiety. Universities provide counselling and support services, and talking early to a supervisor, a trusted person or a professional helps. Anyone in immediate danger should contact local emergency services or a crisis line.

## Peer review

Journals send submissions to two or more expert reviewers, whose identities may be hidden from the authors (single-anonymous), hidden both ways (double-anonymous), or open. Peer review catches many errors, but it is inconsistent. Douglas Peters and Stephen Ceci (1982) resubmitted 12 already-published articles, with changed author names and institutions, to the same psychology journals that had published them. Only 3 of 38 editors and reviewers recognised them; of the 9 that went through review, 8 were rejected, often for "serious methodological flaws". Preprint servers such as PsyArXiv now let researchers share work before review and receive wider feedback.

A good review summarises the claims, separates major problems (that threaten the conclusions) from minor ones, checks that data and code are available, and is specific and courteous. When responding, answer every point, quote each change, and explain disagreements with evidence.

## Worked examples

**Example 1: From topic to question.** Topic: "social media and teenage wellbeing".

1. Narrow the population and exposure: 13- to 16-year-olds; time spent passively scrolling versus messaging friends.
2. Name a theory-based prediction: passive use predicts lower mood through social comparison; messaging does not.
3. Choose a design: correlational surveys cannot separate cause and effect, so use experience sampling (several short surveys a day for two weeks), giving within-person estimates: on days a teenager scrolls more than usual, is their mood lower later that day?
4. Check FINER: feasible with school partners and a phone app; novel if within-person effects of different types of use are rarely separated; ethical approval needed for minors, with parental consent and a plan for participants who report distress.
5. Plan analysis: multilevel model with days nested in participants; preregister the hypotheses, sample size justification and exclusion rules.

**Example 2: A small meta-analysis.** Five studies of the same intervention report:

| Study | d | n per group | variance v | weight w = 1/v |
|---|---|---|---|---|
| A | 0.60 | 20 | 0.1045 | 9.6 |
| B | 0.45 | 25 | 0.0820 | 12.2 |
| C | 0.10 | 100 | 0.0200 | 49.9 |
| D | 0.30 | 40 | 0.0506 | 19.8 |
| E | 0.05 | 150 | 0.0133 | 75.0 |

1. Variance for study A: (20 + 20) / (20 x 20) + 0.60^2 / (2 x 40) = 0.1 + 0.0045 = 0.1045.
2. Sum of weights = 166.5. Sum of w x d = 5.76 + 5.49 + 4.99 + 5.94 + 3.75 = 25.93.
3. Fixed-effect estimate = 25.93 / 166.5 = 0.156; standard error = sqrt(1 / 166.5) = 0.078; 95% CI about 0.004 to 0.31.
4. Heterogeneity: Q = 4.35 on 4 degrees of freedom (p = 0.36); I squared = (4.35 - 4) / 4.35, about 8%. A random-effects model gives almost the same answer, 0.166.
5. Compare the simple unweighted average of the five d values, 0.30. Weighting halves it, because the two largest studies found the smallest effects.
6. Small studies with big effects are a warning sign of publication bias; show a funnel plot, run sensitivity analyses and say the true effect may be near zero.

**Example 3: Spotting a design problem.** A thesis chapter reports a significant interaction found after testing four possible moderators, none mentioned in the preregistration, and describes it as "as predicted".

1. The analysis is exploratory, because the moderators were not in the plan.
2. With four tests at alpha = 0.05 and no true effects, the chance of at least one false positive is 1 - 0.95^4, about 0.19.
3. Fix: label it exploratory, report all four tests, and if it matters, test it in a new preregistered study.

## Common mistakes

- Starting data collection before the question, hypotheses and analysis plan are clear.
- Treating a narrative review as if it were systematic.
- Writing a preregistration so vague that almost any analysis fits it, or deviating from it without saying so.
- Averaging effect sizes without weighting, or ignoring heterogeneity and small-study effects in a meta-analysis.
- Promising open data in a paper without having asked participants' consent to share.
- Seeing ethical review as paperwork rather than as protection for participants.

## Key terms

- **FINER criteria**: feasible, interesting, novel, ethical, relevant.
- **Systematic review**: a review that answers a focused question using a pre-specified, reproducible search and selection method.
- **PRISMA**: reporting guideline for systematic reviews and meta-analyses.
- **Preregistration**: a public, time-stamped research plan made before seeing the data.
- **Registered report**: an article format peer-reviewed and accepted in principle before results are known.
- **Confirmatory versus exploratory analysis**: tests planned in advance versus analyses suggested by the data.
- **Random-effects meta-analysis**: pooling that allows true effects to vary between studies.
- **I squared**: estimated share of variation in study results due to real differences rather than chance.
- **Funnel plot**: effect sizes plotted against precision, used to look for small-study effects.
- **FAIR data**: data that are findable, accessible, interoperable and reusable.
- **Research ethics committee (IRB)**: independent body that approves research with human participants.

## Check yourself

1. Why is "social media and wellbeing" not yet a research question?
Answer: It names a topic but not a specific comparison or estimate, a population, or why the answer matters; a question needs all three.

2. How does a registered report differ from a preregistration?
Answer: A preregistration is a public plan; a registered report is reviewed and accepted by a journal before the results are known, and published whatever they show.

3. What did Scheel, Schijen and Lakens (2021) find?
Answer: 96% of standard psychology reports found support for their first hypothesis, compared with 44% of registered reports.

4. In a fixed-effect meta-analysis, why do larger studies get more weight?
Answer: Their effect sizes have smaller sampling variance, and weights are the inverse of the variance.

5. Name the three Belmont Report principles.
Answer: Respect for persons, beneficence and justice.

6. What did Peters and Ceci's 1982 study suggest about peer review?
Answer: That it is inconsistent: most resubmitted published articles went unrecognised, and 8 of the 9 reviewed were rejected.

7. Why is removing names not always enough to share data openly?
Answer: Detailed combinations of other variables can still identify people, so data may remain personal data under laws such as the GDPR; consent for sharing must also be planned.

## Sources and further reading

- [English Wikipedia](https://en.wikipedia.org): articles on preregistration, registered reports, meta-analysis, funnel plots, PRISMA, FAIR data, the Belmont Report and peer review, with references to the original papers.
- [EUR-Lex](https://eur-lex.europa.eu): the full text of the General Data Protection Regulation, Regulation (EU) 2016/679, especially the articles on research and special categories of data.
- [OpenIntro Statistics](https://www.openintro.org/book/os/): free textbook for revising the inference and regression needed for sample-size planning and meta-analysis.
- [Wikibooks](https://en.wikibooks.org): free books on research methods, statistics with R and academic writing.
