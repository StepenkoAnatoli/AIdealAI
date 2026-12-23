---
title: Psychotherapy Research
subject: 0313/clinical-psychology
order: 3
levels: [7, 8]
sources: [wikipedia-en, openintro-statistics, arxiv]
further_reading: [statpearls]
---
# Psychotherapy Research

How do we know whether a talking therapy works, for whom, and why? This lesson, written for graduate students, follows the field from Eysenck's 1952 challenge through randomised controlled trials and meta-analysis to today's debates: researcher allegiance, publication bias, the "common factors" argument, and digital mental health. It assumes lesson 1 (what CBT and other therapies are) and lesson 2 (diagnosis and assessment). It is about evaluating evidence, not about choosing a treatment for yourself; that decision belongs with a qualified professional. Anyone in immediate danger should contact local emergency services or a crisis line.

## A short history of the evidence

- **1952.** Hans Eysenck reviewed outcome reports and claimed that about two-thirds of neurotic patients improved within two years whether or not they had therapy. His method was crude, but the challenge was fair: improvement after therapy is not proof that therapy caused it.
- **1977.** Mary Lee Smith and Gene Glass pooled 375 controlled studies in one of the first **meta-analyses** in psychology. The average standardised difference between treated and untreated groups was about d = 0.68, meaning the average treated person ended up better off than roughly 75 percent of untreated people. They found little difference between types of therapy.
- **1980s to 1990s.** Trials became stricter: manualised treatments, diagnostic inclusion criteria, independent assessors. In 1998 Dianne Chambless and Steven Hollon set criteria for "empirically supported therapies", such as at least two good trials by independent teams.
- **2000s onwards.** Large meta-analyses, trial registration, network meta-analysis and individual participant data analyses refine and sometimes shrink earlier estimates.

## How a therapy trial is built

The **randomised controlled trial (RCT)** is the core design. Random allocation balances known and unknown prognostic factors between groups, so a difference in outcome can be attributed to the treatment. But psychotherapy trials face problems drug trials do not.

- **No true placebo.** Patients know they are receiving therapy, and therapists know what they deliver, so trials cannot be double-blind. Outcome assessors can be blinded, and self-report outcomes are especially open to expectation effects.
- **The comparison condition sets the effect size.** A **waiting list** controls for the passage of time; **care as usual** for ordinary services; an **attention** or "psychological placebo" condition for contact and expectation; an **active comparator** for a rival therapy. In Pim Cuijpers and colleagues' 2018 analysis of depression trials, the average effect against waiting lists was g = 0.89 but against care as usual g = 0.61. A 2014 network meta-analysis led by Toshi Furukawa suggested waiting lists may even act as a **nocebo**: people told to wait may improve less than they would with no instructions at all, though that difference shrank after adjusting for publication bias.
- **Efficacy versus effectiveness.** An efficacy trial asks whether a therapy can work under ideal conditions; an effectiveness or pragmatic trial asks whether it works in routine services with typical patients and therapists.
- **Therapist effects.** Patients are nested within therapists, and therapists differ in results. Analyses that ignore this clustering overstate precision.
- **Outcomes and follow-up.** Symptom scales at the end of treatment are common; relapse, functioning, quality of life and harms over the long term are measured less often.

Effect sizes are usually standardised mean differences: Cohen's d, or Hedges' g, which corrects d for small samples. A useful translation is the **number needed to treat (NNT)**, the number of patients who must receive the therapy rather than the control for one extra good outcome. Under common assumptions, d = 0.5 corresponds to an NNT of about 4.

## Meta-analysis and its biases

A meta-analysis combines effect sizes, weighting each study by its precision (usually the inverse of its variance). A **random-effects** model assumes the true effect varies between studies and estimates that spread (tau squared, with the I squared statistic describing how much variation is beyond chance). Three biases are central in this field.

**Publication bias.** Studies with significant results are more likely to be published. Ellen Driessen, Steven Hollon and colleagues (2015) traced 55 psychotherapy trials for depression funded by the US National Institutes of Health; 13 had never been published. Adding the unpublished data cut the pooled effect against controls from g = 0.52 to g = 0.39, about a quarter smaller. Funnel plots, trim-and-fill and selection models try to correct for missing studies, but all rely on assumptions.

**Risk of bias.** Small trials with poor allocation concealment, unblinded assessors or completer-only analyses tend to show larger effects. Cuijpers and colleagues' 2018 review, titled "Was Eysenck right after all?", pooled 369 comparisons of psychotherapy for adult depression. The unadjusted effect was g = 0.70; restricted to Western trials with low risk of bias it was about 0.38; adjusting together for publication bias, risk of bias and waiting-list controls gave about 0.31. The authors concluded therapy works, but less well than the raw literature suggests.

**Researcher allegiance.** Trials tend to favour the therapy the investigators developed or prefer. A 2013 overview by Thomas Munder and colleagues of 30 meta-analyses found an average allegiance-outcome correlation of about r = 0.26. Whether this reflects bias (unequal implementation, selective reporting) or real expertise in delivering one's own therapy well is debated; the practical remedy is trials run by teams with balanced or neutral allegiance.

Time trends are a further puzzle. In 2015 Tom Johnsen and Oddgeir Friborg reported that CBT's effects for depression had declined since the 1970s. Ioana Cristea and colleagues (2017) reanalysed the question with more trials and corrected methods and found publication year was not a reliable predictor; the apparent decline was probably spurious. Both papers are worth reading as a lesson in how analytic choices shape conclusions.

## Evidence-based therapies

National guidelines, such as those of the UK's National Institute for Health and Care Excellence (NICE) and the American Psychological Association, recommend therapies with consistent trial support for specific problems. Examples with strong evidence include:

| Problem | Therapies with good trial evidence |
|---|---|
| Depression | CBT, behavioural activation, interpersonal therapy, problem-solving therapy, some short psychodynamic therapies |
| Anxiety disorders and OCD | CBT with exposure; exposure and response prevention for OCD |
| PTSD | trauma-focused CBT, prolonged exposure, cognitive processing therapy, EMDR |
| Eating disorders in young people | family-based treatment |
| Recurrent self-harm with emotional dysregulation | dialectical behaviour therapy |

**CBT** is the most tested family of therapies, partly because its structure is easy to manualise and measure, so "most studied" and "most effective" should not be confused. Third-wave approaches such as acceptance and commitment therapy and mindfulness-based cognitive therapy have growing evidence, the latter especially for preventing relapse in recurrent depression.

## The common-factors debate

In 1936 Saul Rosenzweig suggested that different therapies might work equally well because they share features, borrowing the Dodo's verdict from *Alice in Wonderland*: "everybody has won, and all must have prizes". Lester Luborsky and colleagues revived the phrase in 1975 after finding few differences between therapies in comparative studies, and Bruce Wampold's book *The Great Psychotherapy Debate* (2001; second edition with Zac Imel, 2015) built the modern **contextual model**.

**The common-factors position.** Change comes mainly from elements shared by all bona fide therapies: a trusting relationship, a credible explanation of the problem, expectations of improvement and tasks that the patient carries out. Evidence offered includes the small differences between bona fide therapies in direct comparisons, the size of therapist effects, and the **therapeutic alliance**. A 2018 meta-analysis led by Christoph Flückiger, covering 295 studies and over 30,000 patients, found an alliance-outcome correlation of about r = 0.28. Jerome Frank's *Persuasion and Healing* (1961) is the classic source of this view.

**The specific-factors position.** Specific techniques matter for specific problems. Exposure is hard to replace for phobias and OCD; Wampold's 1997 meta-analysis and similar work pooled many comparisons of similar therapies, which may hide real differences; alliance correlations are correlational, so early symptom improvement may produce a good alliance rather than the reverse; and some therapies cause harm, which equivalence would not predict.

Most researchers now take a middle view: common factors are powerful, and some techniques add a lot for some disorders. The more useful questions are which mechanisms produce change and how to match treatments to people. Alan Kazdin (2007) argued that despite decades of trials, we can explain how few therapies work; mediation analyses need temporal order and repeated measures, which most trials lack.

## Digital mental health

Digital interventions range from guided internet-delivered CBT, with a few minutes of therapist support a week, to stand-alone smartphone apps and, now, chatbots.

- **Guided internet CBT.** A 2018 meta-analysis by Per Carlbring and colleagues of 20 trials (1,418 participants) directly comparing guided internet CBT with face-to-face CBT found essentially no difference at post-treatment (g = 0.05).
- **Smartphone apps.** Jake Linardon and colleagues (2019) pooled 66 RCTs. Against controls, apps reduced depressive symptoms by g = 0.28 and generalized anxiety by g = 0.30, but against active comparisons the effects were small and not significant. Waiting-list controls produced larger effects than active ones.
- **Engagement.** Real-world use is low. Amit Baumel and colleagues (2019) analysed usage data from 93 Android mental health apps and found a median of only 3.9 percent of users still opening an app 15 days after installing it.
- **Chatbots and AI.** Trials of conversational agents are recent and often small or company-funded. Open questions include safety (how a system responds to someone in crisis), privacy, and whether effects last. Any responsible digital tool must route people in danger to emergency services and human professionals.

Low-intensity human approaches matter too. In the Friendship Bench trial (Dixon Chibanda and colleagues, 2016), lay health workers in Harare, Zimbabwe delivered problem-solving therapy on park benches outside clinics; across 24 clinics and 573 participants, symptoms at six months were substantially lower than with enhanced usual care. Such **task-sharing** is one of the most promising ways to close the global treatment gap.

## Open problems and doing research

- **Mechanisms**: what changes first, and what causes what? Designs with frequent measurement and dismantling trials help.
- **Personalisation**: predicting who benefits from which therapy, using individual participant data and machine learning, while avoiding overfitting.
- **Harms and deterioration**: side effects of therapy are under-reported.
- **Durability**: relapse after successful treatment and the value of booster sessions.
- **Generalisability**: most trials come from high-income countries; culturally adapted therapies need their own testing.
- **Implementation**: why effective therapies are delivered poorly or rarely in routine services.

A doctoral researcher in this area typically registers a protocol in advance, follows reporting standards such as CONSORT for trials and PRISMA for systematic reviews, works with open individual participant data, and learns multilevel modelling and meta-analysis. Good questions often come from tensions in the literature: two well-run meta-analyses that disagree, an effect that disappears in low-risk-of-bias trials, or a therapy that works in trials but not in services.

## Worked examples

**Example 1: Translating effect sizes.** Smith and Glass reported d = 0.68.
1. If outcomes are roughly normal with equal spread, the average treated person sits 0.68 standard deviations above the control mean.
2. The proportion of the control distribution below that point is the normal cumulative probability at 0.68, about 0.75.
3. So the average treated person did better than about 75 percent of untreated people (this is Cohen's U3).
4. Using the Kraemer-Kupfer formula NNT = 1 / (2 x Phi(d / sqrt 2) - 1): for d = 0.5, Phi(0.354) is about 0.638, so NNT = 1 / 0.276, about 3.6, rounded up to 4.

**Example 2: Planning a trial.** You expect d = 0.5 against care as usual, two-sided alpha 0.05, power 0.80.
1. Approximate sample per arm: n = 2 x (1.96 + 0.84)^2 / d^2 = 2 x 7.84 / 0.25, about 63, or about 64 using the t-distribution.
2. If the realistic effect after bias adjustment is d = 0.3: n = 2 x 7.84 / 0.09, about 175 per arm.
3. Therapist clustering and dropout increase the numbers further. Many early trials with 20 to 30 per arm could not reliably detect such effects; when such small trials are published only if significant, they overstate effects.

**Example 3: Pooling three trials.** Trials report g = 0.8 (variance 0.09), 0.4 (0.04) and 0.2 (0.01).
1. Weights are 1/variance: 11.1, 25 and 100.
2. Pooled g = (0.8 x 11.1 + 0.4 x 25 + 0.2 x 100) / (11.1 + 25 + 100) = (8.89 + 10 + 20) / 136.1, about 0.29.
3. Standard error = sqrt(1 / 136.1), about 0.086.
4. The large precise trial dominates. If the small trials are also the ones with high risk of bias, the unweighted average (0.47) would badly mislead. A funnel plot showing small trials with large effects would suggest small-study bias.

**Example 4: Spotting allegiance.** A trial reports that a new therapy beats CBT. The authors developed the new therapy, the CBT arm was delivered by trainees with no supervision, and only completers were analysed.
1. Allegiance: the developers ran the trial.
2. Unequal implementation: the comparator was not delivered at full strength.
3. Attrition bias: completer analysis can exaggerate differences.
4. A fair test would use expert therapists in both arms, intention-to-treat analysis, blinded assessors and a pre-registered primary outcome, ideally run by a team with mixed allegiances.

## Common mistakes

- Comparing effect sizes across trials that used different control conditions.
- Treating "most studied" as "most effective".
- Taking the Dodo bird verdict to mean technique never matters.
- Reading an alliance-outcome correlation as proof the alliance causes improvement.
- Ignoring unpublished trials and risk of bias when summarising evidence.
- Judging an app by downloads or by trials against waiting lists only.
- Assuming a digital tool can replace crisis care.

## Key terms

- **Randomised controlled trial (RCT)**: a study that randomly assigns participants to conditions to estimate causal effects.
- **Meta-analysis**: a statistical synthesis of results from many studies.
- **Hedges' g / Cohen's d**: standardised mean differences between groups.
- **Number needed to treat (NNT)**: how many people must be treated for one extra good outcome.
- **Publication bias**: the tendency for positive results to be published more often.
- **Researcher allegiance**: investigators' preference for a therapy, associated with better results for it.
- **Waiting-list control**: a comparison group that receives treatment after the trial.
- **Efficacy / effectiveness**: performance under ideal trial conditions / in routine practice.
- **Common factors**: features shared by therapies, such as alliance and expectation.
- **Therapeutic alliance**: agreement on goals and tasks plus the bond between patient and therapist.
- **Task-sharing**: training non-specialists to deliver psychological help under supervision.

## Check yourself

1. Why was Eysenck's 1952 claim important even though his method was weak?
Answer: It pointed out that improvement after therapy might be spontaneous, so controlled comparisons were needed.

2. Why do waiting-list controlled trials give larger effects than trials using care as usual?
Answer: Waiting lists control only for time; care as usual already provides some help, and waiting may even reduce improvement (a possible nocebo effect).

3. What happened to the pooled effect when Driessen and colleagues added unpublished NIH-funded trials?
Answer: It fell from g = 0.52 to g = 0.39, about 25 percent smaller.

4. Give two explanations for the researcher allegiance effect.
Answer: Bias (unequal delivery, selective analysis or reporting) or genuine expertise in delivering one's own therapy.

5. What does an alliance-outcome correlation of about 0.28 tell us, and what does it not?
Answer: It shows a moderate association; it does not show the direction of causation, because early improvement can strengthen the alliance.

6. What is the main limitation of smartphone app evidence identified in this lesson?
Answer: Effects shrink against active controls and real-world engagement is very low.

7. About how many participants per arm would you need to detect d = 0.3 with 80 percent power at alpha 0.05?
Answer: About 175 per arm, before allowing for dropout and therapist clustering.

8. Name two open problems in psychotherapy research.
Answer: Any two of: mechanisms of change, personalisation, harms, durability, generalisability across cultures, implementation.

## Sources and further reading

- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): "Dodo bird verdict", "Common factors theory", "Meta-analysis", "Publication bias" and "Number needed to treat".
- [OpenIntro Statistics](https://www.openintro.org/book/os/): inference for two means, power and sample size.
- [StatPearls (NCBI Bookshelf)](https://www.ncbi.nlm.nih.gov/books/NBK430685/): review chapters on cognitive behavioural therapy and psychotherapy.
- [arXiv preprints](https://arxiv.org): methodological work on meta-analysis and on evaluating conversational AI for mental health; check whether a preprint has been peer reviewed.
- Further reading (original papers): Cuijpers, Karyotaki, Reijnders and Ebert, "Was Eysenck right after all? A reassessment of the effects of psychotherapy for adult depression" (2018); Driessen and colleagues, "Does publication bias inflate the apparent efficacy of psychological treatment for major depressive disorder?" (PLOS ONE, 2015, open access); Linardon and colleagues, "The efficacy of app-supported smartphone interventions for mental health problems" (World Psychiatry, 2019).
