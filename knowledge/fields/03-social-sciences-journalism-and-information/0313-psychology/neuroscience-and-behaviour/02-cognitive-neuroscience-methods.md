---
title: Methods in Cognitive Neuroscience
subject: 0313/neuroscience-and-behaviour
order: 2
levels: [6, 7]
sources: [wikipedia-en, openintro-statistics]
further_reading: [sep, arxiv]
---
# Methods in Cognitive Neuroscience

The first lesson in this subject named the main tools for studying the living brain. This lesson explains how they work, what each actually measures, and how results can mislead. Every method trades off timing, spatial detail, cost and the kind of conclusion it allows. Knowing those trade-offs and the statistical traps of imaging, from a scan of a dead fish to brain-behaviour studies that were far too small, lets you read neuroscience claims critically and design studies that hold up.

## Measuring electrical activity: EEG and ERPs

**Electroencephalography (EEG)** records voltage differences between electrodes on the scalp. The German psychiatrist Hans Berger published the first human EEG recordings in 1929. The signal does not come from single action potentials. It comes mainly from the summed **postsynaptic potentials** of many thousands of cortical pyramidal neurons that are lined up in parallel and active at the same time. Activity in deep structures, or in neurons arranged in random directions, largely cancels out before it reaches the scalp.

EEG's great strength is **temporal resolution**: it tracks changes on the scale of milliseconds, the speed at which thinking actually happens. Its weakness is **spatial resolution**. The skull smears the electrical field, and the **inverse problem** means that many different arrangements of sources inside the head could produce the same pattern on the scalp, so locating a source requires extra assumptions.

Raw EEG is dominated by ongoing rhythms (such as the alpha rhythm, around 8 to 12 cycles per second, strongest when the eyes are closed) and noise. To see the brain's response to a particular event, researchers repeat the event many times and average the recordings time-locked to it. The result is an **event-related potential (ERP)**. Averaging works because the event-locked response is the same each time while noise is random: the signal-to-noise ratio improves with the square root of the number of trials. Two well-studied components:

- **P300**: a positive deflection roughly 300 milliseconds or more after a rare, task-relevant stimulus, first described by Samuel Sutton and colleagues in 1965.
- **N400**: a negative deflection around 400 milliseconds after a word that does not fit its context ("He spread the warm bread with socks"), reported by Marta Kutas and Steven Hillyard in 1980.

EEG is cheap, portable and safe, so it is widely used with infants and in clinics, for example for epilepsy and sleep disorders.

## MEG: the magnetic side of the same currents

The same neuronal currents that produce EEG also produce tiny magnetic fields. **Magnetoencephalography (MEG)** measures them with extremely sensitive detectors. The fields are roughly a hundred million to a billion times weaker than the Earth's magnetic field, so classic MEG uses superconducting sensors (SQUIDs) cooled with liquid helium inside a magnetically shielded room. David Cohen at MIT made the first recordings around 1968 and improved them with a SQUID in 1972.

MEG has the same millisecond timing as EEG. Magnetic fields pass through the skull with little distortion, so it localises some sources better, though the inverse problem remains. It is most sensitive to currents running parallel to the scalp, so EEG and MEG are complementary. MEG is expensive and traditionally needs a still head; newer wearable sensors (optically pumped magnetometers) allow some movement.

## fMRI and what the BOLD signal measures

**Functional magnetic resonance imaging (fMRI)** is the most used method in human cognitive neuroscience. It does not measure neural activity directly. It measures a consequence of it.

1. When neurons in a region become more active, they use more energy.
2. Local blood flow increases, and it overshoots: more oxygenated blood arrives than the extra activity consumes.
3. Haemoglobin without oxygen (deoxyhaemoglobin) is **paramagnetic**: it distorts the local magnetic field. Oxygenated haemoglobin does not.
4. So when the overshoot lowers the concentration of deoxyhaemoglobin, the MRI signal in that region rises slightly, typically by a few percent at most.

This is the **blood-oxygen-level-dependent (BOLD)** signal, described by Seiji Ogawa and colleagues in 1990. Its time course, the **haemodynamic response**, is slow: it begins a second or two after a brief burst of activity, peaks after roughly 4 to 6 seconds, and takes 15 seconds or more to settle, often dipping below baseline first. This limits fMRI's temporal resolution to about seconds, though clever designs can recover finer timing differences. Spatial resolution is typically a few millimetres per **voxel** (a three-dimensional pixel), and each voxel contains on the order of a million neurons or more.

What does BOLD reflect? In simultaneous recordings in monkeys, Nikos Logothetis and colleagues (2001) found that it tracked **local field potentials**, which mainly reflect synaptic input and local processing, somewhat better than neurons' output spiking. BOLD cannot easily tell excitation from inhibition, since both cost energy, and it depends on blood vessels, which differ between regions, people and ages, so group comparisons must consider vascular differences too.

Analysis usually fits a **general linear model** at every voxel, regressing the predicted BOLD time course for each condition against the measured signal, giving one statistic per voxel. **Multivoxel pattern analysis** asks whether patterns across many voxels distinguish conditions (James Haxby and colleagues, 2001, for object categories), and **functional connectivity** measures how regions' activity rises and falls together, including at rest.

## Lesions and TMS: testing whether a region is necessary

Recording methods are **correlational**: they show that activity accompanies a task, not that the task needs it. To test necessity, researchers interfere with a region.

**Lesion studies** examine people whose brain damage (from stroke, injury or surgery) affects a region. The classic logic is the **double dissociation**: if damage to area A impairs task 1 but not task 2, and damage to area B does the reverse, the tasks rely on at least partly separate processes. **Voxel-based lesion-symptom mapping** (Elizabeth Bates and colleagues, 2003) tests across many patients whether damage at each voxel predicts a deficit. But natural lesions are uncontrolled, strokes follow blood vessels rather than functional boundaries, and the brain reorganises after damage.

**Transcranial magnetic stimulation (TMS)**, introduced by Anthony Barker and colleagues in 1985, passes a brief, strong magnetic pulse from a coil held over the head. The changing field induces an electrical current in the cortex below, which can make neurons fire or disrupt ongoing processing for a moment. Researchers use it to create a reversible "virtual lesion": if stimulating a region at a particular moment slows or impairs a task, that region is likely needed at that moment. TMS reaches only the brain's surface, its spread is uncertain, and its noise and scalp sensation need careful control conditions. Repeated TMS is also an approved, clinician-supervised treatment for some people with depression not helped by other treatments.

| Method | Measures | Timing | Spatial detail | Can show necessity? |
|---|---|---|---|---|
| EEG | summed postsynaptic currents (scalp voltage) | milliseconds | poor (centimetres) | no |
| MEG | magnetic fields from the same currents | milliseconds | moderate | no |
| fMRI | blood oxygenation (BOLD) | seconds | millimetres | no |
| Lesion studies | effects of damage | not applicable | depends on lesion | yes, with caveats |
| TMS | effects of brief disruption | milliseconds to minutes | about a centimetre, surface only | yes, temporarily |

## Reverse inference

A study finds that region X is active when people do task T. That is **forward inference** from task to brain. **Reverse inference** runs the other way: "region X was active in my study, so the participants were engaging process P." Russell Poldrack (2006) showed that this is only as strong as the region's **selectivity**. By Bayes' theorem:

`P(process | activation) = P(activation | process) x P(process) / P(activation)`

If region X activates for many different processes, P(activation) is high and the inference is weak. The insula, for example, is active in tasks involving pain, disgust, interoception, attention, language and more. A widely criticised 2011 newspaper opinion piece argued, from insula activity, that people "love" their phones; many neuroscientists replied in print that the insula's activity could not support that conclusion. Large databases that pool thousands of studies, such as Neurosynth (Tal Yarkoni and colleagues, 2011), make it possible to estimate how selective a region really is and so to quantify reverse inferences.

## The multiple-comparisons problem and the dead salmon

A typical fMRI analysis runs a separate statistical test at each of tens of thousands of voxels. If each test uses a false-positive rate of 5% (p < 0.05), or even 0.1% (p < 0.001), some voxels will cross the threshold by chance alone. The more tests, the more false positives.

In 2009, Craig Bennett, Abigail Baird, Michael Miller and George Wolford presented a poster that made this point memorably. They placed a dead Atlantic salmon in an MRI scanner, "showed" it photographs of people in social situations, and "asked" it to judge their emotions. With an uncorrected threshold, a small cluster of voxels in the salmon's brain appeared to respond. With proper correction for multiple comparisons, nothing did. The paper was published in 2010 and won an Ig Nobel Prize in 2012. The point was not that fMRI is worthless, but that uncorrected statistics produce nonsense.

Corrections include:

- **Family-wise error (FWE) control**, which limits the chance of *any* false positive in the whole brain. The simplest version, the Bonferroni correction, divides the threshold by the number of tests; it is very conservative because neighbouring voxels are correlated.
- **False discovery rate (FDR) control**, which limits the expected *proportion* of false positives among the voxels declared active.
- **Cluster-based inference**, which asks whether a group of adjacent active voxels is larger than chance would produce.

Correction methods can themselves fail. In 2016 Anders Eklund, Thomas Nichols and Hans Knutsson analysed resting-state scans from 499 healthy people as if they were task data, where no true effects should exist. Some common parametric cluster-based methods produced false-positive rates up to 70%, far above the intended 5%, because their assumptions about the spatial smoothness of the noise were wrong. Non-parametric permutation methods behaved correctly. (An early claim in the paper about how many published studies were affected was criticised as too broad.)

A related trap is **circular analysis** ("double dipping"): selecting voxels because they show an effect, then reporting that effect's size in the same data. Edward Vul and colleagues (2009) argued this explained many "puzzlingly high" brain-personality correlations.

## Small samples, unreliable measures and flexible analysis

**Statistical power** is the probability that a study detects a true effect of a given size. Katherine Button and colleagues (2013) estimated that the median power of neuroscience studies was only about 21%. Low power does not only mean missed effects. The effects that *are* found in small studies tend to be overestimates, because only the lucky, inflated estimates cross the significance threshold.

**Brain-wide association studies (BWAS)** correlate individual differences in brain structure or function with traits such as cognitive ability or mental health symptoms. In 2022 Scott Marek, Brenden Tervo-Clemmens and colleagues analysed about 50,000 participants from three large datasets. They noted that the median neuroimaging study had about 25 participants, while true brain-behaviour correlations were typically tiny: in one large sample the median absolute correlation was about 0.01, and the largest that replicated was about 0.16. Samples in the thousands were needed for reliable replication. Their conclusion has been qualified. Tamas Spisak, Ulrike Bingel and Tor Wager (2023) showed that **multivariate** predictive models evaluated with proper cross-validation can replicate with hundreds rather than thousands of participants in some cases. Others argue for **precision** approaches that scan fewer people for many hours each, improving reliability within individuals.

**Reliability** matters because an unreliable measure cannot correlate strongly with anything. Maxwell Elliott and colleagues (2020) found in a meta-analysis that the average test-retest reliability of common task-fMRI measures was poor (mean intraclass correlation about 0.40). Task fMRI can still reliably show which regions a task activates *on average* across people, but individual differences in activation are measured much less reliably.

Finally, analysis choices matter. In the NARPS project (Rotem Botvinik-Nezer and colleagues, 2020), 70 independent teams analysed the same fMRI dataset of 108 participants to test the same nine hypotheses. Agreement varied widely: for only one hypothesis did a large majority of teams report a significant result, while for five hypotheses only about 21% to 37% of teams did. Responses to these problems include **preregistration** of analysis plans, open data and code, standardised pipelines, and reporting effect sizes with uncertainty.

## Worked examples

**Example 1: averaging for an ERP.** A single trial's EEG response has a signal-to-noise ratio of 0.5.

1. Signal-to-noise improves with the square root of the number of trials, N.
2. With 100 trials: 0.5 x √100 = 0.5 x 10 = 5.
3. To double the signal-to-noise ratio from any starting point, you need 4 times as many trials (√4 = 2).

**Example 2: why uncorrected maps light up.** An analysis tests 50,000 voxels at p < 0.001 where no true effect exists.

1. Expected false positives: 50,000 x 0.001 = 50 voxels.
2. Probability of at least one false positive: 1 - 0.999^50,000, which is essentially 1.
3. Bonferroni threshold to keep the family-wise rate at 0.05: 0.05 / 50,000 = 0.000001.

**Example 3: a reverse inference with Bayes' theorem.** Suppose region X activates in 80% of tasks involving reward processing and in 30% of tasks that do not.

1. If, before seeing the data, reward processing is as likely as not (prior 0.5): (0.8 x 0.5) / (0.8 x 0.5 + 0.3 x 0.5) = 0.40 / 0.55 ≈ 0.73.
2. If the prior is 0.2: (0.8 x 0.2) / (0.8 x 0.2 + 0.3 x 0.8) = 0.16 / 0.40 = 0.40.
3. Seeing activation raises the probability, but not to certainty, and the result depends heavily on the prior and on how selective the region is.

**Example 4: sample size for a brain-behaviour correlation.** How many participants are needed for 80% power to detect a correlation at p < 0.05 (two-sided)? Using the standard Fisher-z approximation:

| True correlation | Participants needed (about) |
|---|---|
| 0.5 | 29 |
| 0.3 | 85 |
| 0.1 | 783 |

If true BWAS correlations are around 0.1 or smaller, a study of 25 people is hopeless. Unreliability makes this worse: the observed correlation is roughly the true one times the square root of the product of the two measures' reliabilities. With a true correlation of 0.3 and reliabilities of 0.4 and 0.8, the expected observed correlation is 0.3 x √0.32 ≈ 0.17.

## Common mistakes

- Thinking fMRI measures neuron firing directly; it measures a slow blood-oxygen signal related to synaptic activity.
- Calling an active region the "centre" of a function, or reading minds from one region's activity (weak reverse inference).
- Treating a coloured brain map as a finding without asking how it was corrected for multiple comparisons.
- Believing a dramatic effect from a small study; small samples inflate effects that pass significance.
- Using a measure for individual differences without checking its test-retest reliability.

## Key terms

- **Temporal and spatial resolution**: how finely a method distinguishes moments in time and locations in space.
- **Event-related potential (ERP)**: the average EEG response time-locked to an event.
- **Inverse problem**: the impossibility of uniquely locating sources from measurements outside the head.
- **BOLD signal**: the fMRI signal arising from changes in blood oxygenation after neural activity.
- **Double dissociation**: two lesions with opposite patterns of impairment, suggesting separate processes.
- **Reverse inference**: inferring a mental process from activation in a region.
- **Multiple comparisons problem**: the rise in false positives when many tests are run.
- **Statistical power**: the probability of detecting a true effect of a given size.
- **Test-retest reliability**: how consistent a measure is when repeated.
- **Circular analysis (double dipping)**: selecting and measuring an effect in the same data.

## Check yourself

1. Why can EEG not record most activity from deep brain structures?
Answer: Scalp EEG mainly reflects summed currents from many aligned cortical pyramidal neurons near the surface; deep or randomly oriented sources produce fields that are weak or cancel out at the scalp.

2. Explain in steps why more neural activity produces a higher BOLD signal.
Answer: More activity increases local blood flow beyond what is consumed, lowering the concentration of paramagnetic deoxyhaemoglobin, which reduces field distortion and slightly raises the MRI signal.

3. Why is a double dissociation more convincing than a single dissociation?
Answer: A single dissociation could arise because one task is simply harder; the opposite pattern in another patient or lesion rules that out.

4. What did the dead salmon study demonstrate?
Answer: That running thousands of uncorrected tests produces apparent "activations" even where none can exist, so correction for multiple comparisons is essential.

5. What did Eklund and colleagues find, and what kind of method behaved correctly?
Answer: Some common parametric cluster-based corrections gave false-positive rates up to 70% instead of 5% on null data; non-parametric permutation tests kept the intended rate.

6. In Example 3, what is the posterior probability if the region activates in 80% of reward tasks and 80% of other tasks?
Answer: It equals the prior, because activation is equally likely either way and so carries no information.

7. Give two reasons why many early brain-wide association findings failed to replicate.
Answer: Samples were far too small for the tiny true effects, so significant results were inflated by chance; and many brain measures have low test-retest reliability, which weakens observable correlations.

## Sources and further reading

- [English Wikipedia](https://en.wikipedia.org): articles on electroencephalography, event-related potentials, magnetoencephalography, functional MRI, the haemodynamic response, transcranial magnetic stimulation and the multiple comparisons problem, with references to the original studies.
- [OpenIntro Statistics](https://www.openintro.org/book/os/): free textbook covering hypothesis tests, power, multiple comparisons and correlation, the statistics behind this lesson.
- [arXiv preprints](https://arxiv.org): open preprints of imaging-methods papers, including the preprint version of Eklund, Nichols and Knutsson's study of false-positive rates in cluster-based fMRI inference.
- [Stanford Encyclopedia of Philosophy](https://plato.stanford.edu): the entry "Philosophy of Neuroscience" discusses what imaging can and cannot show about the mind.
