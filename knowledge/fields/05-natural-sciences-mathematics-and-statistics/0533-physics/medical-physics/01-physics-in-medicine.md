---
title: Physics in Medicine
subject: 0533/medical-physics
order: 1
levels: [6]
sources: [light-and-matter, wikipedia-en]
further_reading: [openstax-university-physics, nist-codata, who-publications, medlineplus]
---
# Physics in Medicine

Medical physics applies physics to diagnosing and treating disease: X-ray, CT, MRI, ultrasound, nuclear medicine and radiotherapy machines all rest on it, and medical physicists work with doctors to keep them accurate and safe. This lesson explains how X-ray imaging, CT, MRI, ultrasound and PET form their images, how radiation dose is measured and what the safety units mean, and the principles of radiotherapy. It teaches the physics, not clinical practice: decisions about any person's imaging or treatment belong to qualified health professionals, under local regulations.

## X-rays: shadows of the body

In November 1895 Wilhelm Röntgen discovered a penetrating radiation he called X-rays; within weeks he had imaged the bones of his wife's hand. He received the first Nobel Prize in Physics in 1901.

**Making X-rays.** In an X-ray tube, electrons are accelerated through a high voltage (typically tens of kilovolts to about 150 kV in diagnostic imaging) and slam into a metal target, usually tungsten. Two processes produce X-rays:

- **Bremsstrahlung** ("braking radiation"): electrons decelerating near nuclei emit a continuous spread of energies, up to the electron's energy (100 keV for a 100 kV tube).
- **Characteristic radiation**: an electron knocks out an inner-shell electron; an outer electron drops into the hole, emitting a photon of an energy fixed by the element.

About 99 % of the energy becomes heat, so targets rotate and are cooled.

**Attenuation.** A narrow X-ray beam passing through a thickness x of uniform material is weakened exponentially:

`I = I₀ e^(−μx)`

where μ is the **linear attenuation coefficient**. The thickness that halves the intensity is the **half-value layer**, `HVL = ln 2 / μ`. At diagnostic energies two interactions dominate:

- the **photoelectric effect**, in which the photon is absorbed completely. Its probability rises steeply with atomic number Z (roughly as Z³) and falls steeply with photon energy (roughly as 1/E³);
- **Compton scattering**, in which the photon bounces off an electron and loses some energy. It depends mainly on electron density, not Z.

Bone's calcium (Z = 20) and phosphorus (Z = 15) absorb far more strongly than the hydrogen, carbon and oxygen of soft tissue, so bone looks white and air-filled lungs dark. High-Z contrast agents (iodine, barium) show blood vessels or the gut. An ordinary radiograph is a **projection**: everything along each ray is superimposed in one shadow.

## Computed tomography (CT)

CT removes the superposition. An X-ray tube and detectors rotate around the patient, measuring attenuation along thousands of lines through each slice from hundreds of angles, and a computer solves the **inverse problem**: what map of μ would produce those measurements? (Classic method: **filtered back-projection**; iterative methods can lower dose.) The mathematics goes back to Johann Radon (1917) and was applied to imaging by Allan Cormack in the 1960s. Godfrey Hounsfield built the first clinical scanner at EMI; the first scan of a patient (a brain) was made on 1 October 1971 at Atkinson Morley Hospital in London. Hounsfield and Cormack shared the 1979 Nobel Prize in Physiology or Medicine.

CT images are displayed in **Hounsfield units (HU)**, a scale of attenuation relative to water:

`HU = 1000 × (μ − μ_water) / (μ_water − μ_air)`

Water is 0 HU and air −1000 HU; fat is somewhat negative, most soft tissues a few tens of HU, and dense bone can exceed +1000 HU. CT is fast and excellent for bone, lung and bleeding, but its doses are much larger than a plain radiograph's, so each scan should be justified.

## Magnetic resonance imaging (MRI)

MRI uses no ionising radiation. It images the **hydrogen nuclei** (protons) in water and fat, which make up most of the body.

1. **Alignment.** Protons are tiny magnets. In a strong field B₀ (typically 1.5 or 3 tesla, from superconducting coils), slightly more align with the field than against it, giving a small net magnetisation.
2. **Precession.** Each proton's spin axis precesses around B₀ at the **Larmor frequency**: `f = (γ/2π) B₀`, where γ/2π ≈ 42.58 MHz per tesla for protons. That is about 63.9 MHz at 1.5 T and 127.7 MHz at 3 T: radio frequencies.
3. **Excitation.** A radio pulse at the Larmor frequency (**resonance**) tips the magnetisation away from B₀; as it precesses it induces a small signal in receiver coils.
4. **Relaxation.** **T1** is the time constant for regaining alignment along B₀; **T2** for the transverse signal to decay as spins fall out of step. They differ between tissues (fat, grey and white matter, fluid), and pulse timing can weight the image towards either, which gives MRI its excellent soft-tissue contrast.
5. **Locating the signal.** **Gradient coils** make the Larmor frequency vary with position, so frequency and phase encode where the signal came from; a Fourier transform builds the image. Switching gradients causes the loud knocking noise.

Paul Lauterbur (gradient encoding, 1973) and Peter Mansfield (fast imaging methods) shared the 2003 Nobel Prize in Physiology or Medicine.

The main hazards come from the always-on magnet, which can pull iron objects in violently and affect some implants, and from radio-frequency heating, which scanners limit. Everyone is screened before entering the room.

## Ultrasound

A hand-held piezoelectric **transducer** sends short pulses of sound (a few MHz up to about 15 MHz) into the body and listens for echoes.

- **Depth from timing.** Sound travels through soft tissue at about 1540 m/s (the value scanners assume). An echo returning after time t came from depth `d = c t / 2` (the factor 2 because the sound goes there and back).
- **Echoes from impedance changes.** Each tissue has an **acoustic impedance** Z = ρc (density times sound speed). At a boundary hit head-on, the fraction of intensity reflected is `R = ((Z₂ − Z₁) / (Z₂ + Z₁))²`. Soft tissues differ only slightly, so weak echoes return from many depths to build an image. Tissue and air differ by a factor of thousands, so nearly all sound is reflected: hence the coupling gel, and why ultrasound cannot see through lungs or bowel gas.
- **Resolution versus depth.** Higher frequencies have shorter wavelengths (λ = c/f) and finer detail but are absorbed more, so they cannot reach as deep.
- **Doppler.** Sound reflected from moving blood cells is shifted in frequency by `Δf = 2 f v cos θ / c`, where v is the blood speed and θ the angle between the beam and the flow. This measures blood flow, for example in the heart or in narrowed arteries.

Ultrasound is portable, cheap, real-time and uses no ionising radiation, hence its wide use in pregnancy (pioneered by Ian Donald in Glasgow in the 1950s). At high power it can heat tissue, so machines display safety indices.

## Positron emission tomography (PET)

PET images **function** rather than structure. The patient receives a tiny amount of a tracer labelled with a **positron-emitting** isotope, most often **fluorodeoxyglucose (FDG)**, a glucose analogue carrying fluorine-18 (half-life about 110 minutes, made in a cyclotron). Glucose-hungry cells, such as many cancers and active brain regions, take up more. The physics:

1. A fluorine-18 nucleus decays, emitting a positron (the electron's antiparticle).
2. The positron travels a millimetre or so in tissue, slows down and **annihilates** with an electron.
3. Their rest energy becomes two 511 keV photons (each `m_e c²`) flying off in almost exactly opposite directions, conserving momentum.
4. A detector ring records photon pairs arriving **in coincidence** (within nanoseconds). Each pair defines a line through the annihilation point; millions of lines are reconstructed into a 3D map of the tracer, much as in CT.

PET is usually combined with CT or MRI to lay function over anatomy.

## Radiation dose and safety units

X-rays, gamma rays and decay particles are **ionising radiation**: they can break chemical bonds, including in DNA. Effects depend on the energy deposited, the tissue and the radiation type:

| Quantity | Unit | Meaning |
|---|---|---|
| activity | becquerel (Bq) | one radioactive decay per second |
| absorbed dose D | gray (Gy) | energy absorbed per kilogram of tissue; 1 Gy = 1 J/kg |
| equivalent dose H | sievert (Sv) | absorbed dose times a radiation weighting factor w_R (1 for X-rays, gamma rays and electrons; 20 for alpha particles) |
| effective dose E | sievert (Sv) | sum over organs of equivalent dose times tissue weighting factors; a single number for overall stochastic risk |

Two kinds of harm are distinguished:

- **Tissue reactions** (deterministic effects), such as skin reddening or cataracts, appear only above a threshold dose and worsen with dose. Diagnostic imaging normally stays far below these thresholds.
- **Stochastic effects**, chiefly a raised chance of cancer years later. Regulators assume risk is proportional to dose with no safe threshold (the **linear no-threshold** model). Supporters call it the prudent assumption; critics argue it overstates risk at very low doses, where direct evidence is statistically weak. Protection rules use it either way.

**Typical effective doses** for adults (RadiologyInfo.org, figures as listed in 2026; real doses vary with body size and technique):

| Exam or source | Approximate effective dose |
|---|---|
| chest X-ray | 0.1 mSv |
| screening mammogram | 0.28 mSv |
| CT head | 1.6 mSv |
| CT chest | 6.1 mSv |
| CT abdomen and pelvis | 7.7 mSv |
| natural background in the USA, per year | about 3 mSv |

Radiation protection rests on three principles set out by the International Commission on Radiological Protection (ICRP, Publication 103, 2007):

1. **Justification**: an exposure must do more good than harm.
2. **Optimisation**: doses are kept **as low as reasonably achievable (ALARA)**, using time, distance (intensity from a small source falls as 1/r²) and shielding.
3. **Dose limits**: for workers, 20 mSv per year averaged over five years (at most 50 mSv in any year); for the public, 1 mSv per year from planned sources. Patients have no fixed limit, since the benefit is theirs, but justification and optimisation apply.

## Radiotherapy in principle

Radiotherapy uses high doses of ionising radiation to kill cancer cells. The physics challenge is to give the tumour a lethal dose while sparing healthy tissue.

- **Beams from many directions.** A **linear accelerator** produces megavoltage X-ray beams. Beams from many directions overlap only at the tumour, which receives a far higher dose than the tissue each beam crosses. Movable leaves shape each beam to the tumour outline, and **intensity-modulated** techniques sculpt the dose further.
- **Fractionation.** The total dose (often tens of grays) is split into many smaller daily doses over weeks. Normal tissues repair radiation damage between sessions better than many tumours do, so fractionation widens the gap between killing the tumour and harming the patient.
- **Protons.** A proton beam deposits most of its energy in a sharp **Bragg peak** near the end of its range and almost none beyond, so choosing the energy places the peak in the tumour and can spare organs behind it.
- **Brachytherapy** places sealed radioactive sources inside or next to the tumour, so the dose falls off steeply with distance.

Each treatment is planned and checked by radiation oncologists, medical physicists, dosimetrists and radiographers. Errors can be grave: in the Therac-25 accidents of 1985–1987, software faults in a radiotherapy machine caused massive overdoses, which is why independent dose checks and strict quality assurance are standard.

## Worked examples

**Example 1: attenuation and half-value layer.** For a beam with μ = 0.20 cm⁻¹ in soft tissue, find the HVL and the fraction transmitted through 10 cm.

1. HVL = ln 2 / μ = 0.693 / 0.20 ≈ 3.5 cm.
2. Transmitted fraction: e^(−0.20 × 10) = e^(−2) ≈ 0.135, about 13.5 %.

**Example 2: ultrasound timing and wavelength.** An echo comes from a boundary 5.0 cm deep. How long after the pulse does it return, and what is the wavelength at 5.0 MHz?

1. Round trip: 2 × 0.050 m = 0.10 m; t = 0.10 / 1540 ≈ 6.5 × 10⁻⁵ s = 65 μs.
2. λ = c / f = 1540 / 5.0 × 10⁶ ≈ 3.1 × 10⁻⁴ m = 0.31 mm, which sets the scale of the finest detail.

**Example 3: why gel is needed.** Using impedances of about 1.38 MRayl for fat, 1.70 for muscle, 1.63 for typical soft tissue and 0.0004 for air, find the reflected fraction at fat–muscle and at tissue–air boundaries.

1. Fat–muscle: ((1.70 − 1.38) / (1.70 + 1.38))² = (0.32 / 3.08)² ≈ 0.011, about 1 %.
2. Tissue–air: ((1.63 − 0.0004) / (1.63 + 0.0004))² ≈ 0.999, about 99.9 %: without gel, an air gap would reflect almost everything.

**Example 4: PET tracer decay.** A dose of FDG is made 3 hours before a scan. What fraction of its activity remains? (Half-life 109.7 min.)

1. Number of half-lives: 180 / 109.7 ≈ 1.64.
2. Fraction left: 0.5^1.64 ≈ 0.32, about a third, which is why FDG is made nearby and used the same day.

**Example 5: how little energy a gray is.** A tumour of mass 0.50 kg receives 2.0 Gy in one session. How much energy is absorbed, and how much would that heat water?

1. Energy = D × m = 2.0 J/kg × 0.50 kg = 1.0 J.
2. Temperature rise of water: ΔT = D / c = 2.0 / 4186 ≈ 0.0005 K.
3. Radiation is harmful not because of the heat but because each ionisation can break molecules such as DNA.

**Example 6: Doppler shift.** A 5.0 MHz beam meets blood moving at 0.50 m/s at 60° to the beam. Find the frequency shift.

1. Δf = 2 f v cos θ / c = 2 × 5.0 × 10⁶ × 0.50 × 0.5 / 1540.
2. Δf ≈ 1620 Hz, in the audible range; Doppler machines often play it as sound.

## Common mistakes

- Thinking MRI uses X-rays, or that an X-ray or CT leaves the patient radioactive. MRI uses magnets and radio waves, and X-rays stop the instant the beam stops (only nuclear medicine tracers, as in PET, linger briefly).
- Mixing up the gray and the sievert. The gray is physical energy per kilogram; the sievert weights it for radiation type and tissue sensitivity.
- Forgetting the factor 2 in ultrasound depth and Doppler formulas: the sound travels there and back.
- Treating the linear no-threshold model as a measured fact at very low doses. It is a cautious working assumption whose accuracy there is debated.
- Thinking radiotherapy works by heating the tumour. The heating is negligible; the damage is from ionisation.
- Assuming a higher ultrasound frequency is always better. It improves resolution but reduces depth.

## Key terms

- **Bremsstrahlung**: X-rays produced when electrons decelerate near nuclei.
- **Half-value layer**: the thickness that halves a beam's intensity, ln 2/μ.
- **Hounsfield unit**: the CT scale of attenuation relative to water (0) and air (−1000).
- **Larmor frequency**: the precession frequency of nuclear spins in a magnetic field, (γ/2π)B.
- **T1 / T2 relaxation**: recovery of longitudinal magnetisation and decay of transverse magnetisation in MRI.
- **Acoustic impedance**: Z = ρc; differences in Z cause ultrasound echoes.
- **Positron annihilation**: an electron and positron turning into two 511 keV photons travelling in opposite directions.
- **Gray (Gy)**: absorbed dose, one joule per kilogram.
- **Sievert (Sv)**: equivalent or effective dose, weighted for radiation type and tissue.
- **ALARA**: "as low as reasonably achievable", the optimisation principle of radiation protection.
- **Fractionation**: dividing a radiotherapy dose into many smaller sessions.
- **Bragg peak**: the sharp maximum of energy deposition near the end of a proton's range.

## Check yourself

1. Why does bone appear white on an X-ray image?
Answer: Its calcium and phosphorus have higher atomic numbers than soft tissue, so bone absorbs X-rays far more strongly (mainly by the photoelectric effect), leaving less exposure behind it.

2. A tissue has μ = 0.25 cm⁻¹. What is its half-value layer?
Answer: 0.693 / 0.25 ≈ 2.8 cm.

3. An echo returns 130 μs after the pulse. How deep is the reflecting boundary?
Answer: d = ct/2 = 1540 × 130 × 10⁻⁶ / 2 ≈ 0.10 m, about 10 cm.

4. What property of tissue does MRI mainly detect, and why does it give good soft-tissue contrast?
Answer: The magnetisation of hydrogen nuclei in water and fat; different tissues have different T1 and T2 relaxation times, which the pulse timing can emphasise.

5. Why does a PET scanner look for pairs of photons arriving at the same time?
Answer: Annihilation produces two 511 keV photons travelling in opposite directions; detecting both in coincidence fixes a line through the source and rejects unrelated photons.

6. A tissue receives an absorbed dose of 1 mGy from alpha particles. What is its equivalent dose?
Answer: H = w_R × D = 20 × 1 mGy = 20 mSv.

7. Why is radiotherapy usually delivered in many small fractions?
Answer: Normal tissues repair radiation damage between sessions better than many tumours, so fractionation lets a high total dose kill the tumour while limiting harm to healthy tissue.

## Sources and further reading
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 3, chapters on photons (X-rays, Compton scattering) and nuclear physics (medical uses and biological effects).
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the sections on waves and reflection, the Doppler effect, and radioactivity.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): the proton gyromagnetic ratio and the electron rest energy used above.
- [MedlinePlus](https://medlineplus.gov): plain-language pages on X-rays, CT, MRI, ultrasound and PET scans, and what patients can expect.
- [WHO publications](https://www.who.int): WHO material on radiation protection in medical imaging and on ionising radiation and health.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Medical physics", "Magnetic resonance imaging", "Hounsfield scale" and "Proton therapy".
