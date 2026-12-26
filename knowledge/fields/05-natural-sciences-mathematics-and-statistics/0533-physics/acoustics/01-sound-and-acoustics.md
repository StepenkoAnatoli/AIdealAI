---
title: Sound and Acoustics
subject: 0533/acoustics
order: 1
levels: [3, 6]
sources: [light-and-matter, wikipedia-en]
further_reading: [openstax-university-physics, feynman-lectures]
---
# Sound and Acoustics

Acoustics is the science of sound: how it is made, how it travels, how we hear it, and how it behaves in rooms and inside the body. This lesson explains sound as a pressure wave, measures loudness in decibels, shows how strings and pipes make musical notes, works through the Doppler effect, looks at how rooms shape what we hear, and ends with medical ultrasound.

## Sound as a pressure wave

Sound is a **longitudinal** wave: a vibrating object, such as a loudspeaker cone, pushes on the air next to it, squeezing it into a **compression**, then pulls back, leaving a **rarefaction**. Each layer of air passes the push on to the next, so a pattern of tiny pressure variations travels outward while the air itself only jiggles back and forth. Sound needs a medium; it cannot cross a vacuum.

The pressure changes are tiny: ordinary conversation changes air pressure by only a few hundredths of a pascal, against about 101 000 Pa of atmospheric pressure.

The speed of sound depends on the medium's stiffness and density:

`v = √(B / ρ)`

where B is the bulk modulus (how hard the material is to compress) and ρ its density. Stiff materials carry sound fast, which is why sound travels at about 1500 m/s in water and several thousand metres per second in steel. In a gas, the speed depends on temperature, not on pressure. For dry air, v is about 331 m/s at 0 °C and rises by roughly 0.6 m/s for each degree Celsius, giving about 343 m/s at 20 °C.

As with all waves, v = fλ. Humans with healthy hearing detect roughly 20 Hz to 20 000 Hz, corresponding in air to wavelengths from about 17 m down to about 1.7 cm. Because audible wavelengths are similar in size to everyday objects, sound diffracts easily round doorways and obstacles. Sound above the audible range is **ultrasound**; below it, **infrasound**.

## Intensity and decibels

The **intensity** I of a sound is the power it carries per unit area, in W/m². From a small source radiating equally in all directions in open air, the power spreads over a sphere of area 4πr², so intensity falls as 1/r² (the **inverse-square law**).

The ear responds to an enormous range of intensities, about a million million to one between the faintest sound and the threshold of pain. A logarithmic scale is therefore used. The **sound intensity level** is

`β = 10 log₁₀(I / I₀)` decibels (dB), with `I₀ = 10⁻¹² W/m²`

In practice, sound meters measure pressure, and the **sound pressure level** is defined equivalently as L = 20 log₁₀(p / p₀), with p₀ = 20 micropascals, roughly the faintest pressure a young ear can detect at 1 kHz. The factor is 20 rather than 10 because intensity is proportional to pressure squared.

Rules of thumb follow from the logarithms:

| Change | Effect on level |
|---|---|
| intensity ×10 | +10 dB |
| intensity ×2 (two equal sources) | about +3 dB |
| distance ×2 from a point source in open air | about −6 dB |
| sound pressure ×2 | about +6 dB |

Typical levels, roughly: a quiet bedroom 30 dB, conversation 60 dB, busy traffic 80 dB, a loud concert 100 dB or more, pain from about 120 dB.

**Loudness** as perceived is not the same as level. The ear is most sensitive between about 2 and 5 kHz and much less sensitive at low frequencies, so meters often apply **A-weighting**, giving readings in dB(A). As a rough guide, a 10 dB increase is heard as about twice as loud.

Long or repeated exposure to loud sound permanently damages the hair cells of the inner ear. Many workplace rules require action at averaged levels around 80 to 85 dB(A) over a working day, with limits depending on the country, and under many guidelines each 3 dB increase halves the safe exposure time.

## Harmonics and musical instruments

Musical instruments produce notes by setting up **standing waves**, which fit only certain wavelengths into the instrument.

**Strings.** A string fixed at both ends must have a node at each end. The allowed wavelengths are λ = 2L/n, so the frequencies are

`f_n = n v / (2L)`, n = 1, 2, 3, …, with `v = √(T / μ)`

where T is the tension and μ the mass per unit length. The lowest, f₁, is the **fundamental**; the others, whole-number multiples of it, are **harmonics**. Tightening a string raises its pitch; a heavier or longer string lowers it.

**Pipes open at both ends** (such as a flute) have pressure nodes at both open ends. They also give all harmonics: f_n = n v / (2L), with v now the speed of sound in air.

**Pipes closed at one end** have a pressure antinode (displacement node) at the closed end and a pressure node at the open end. The longest wave that fits is four times the length of the pipe, and only **odd** harmonics occur:

`f_n = n v / (4L)`, n = 1, 3, 5, …

So a closed pipe sounds an octave lower than an open one of the same length. In practice, the air just beyond an open end also vibrates, so the effective length is slightly longer than the pipe (an **end correction**).

**Timbre.** A real instrument vibrates in many modes at once. Its **timbre** or tone quality depends on the mix of harmonics and how they start and fade. A flute and a violin playing the same pitch share the fundamental but differ in their harmonics. Drums and bells have overtones that are not whole-number multiples of the fundamental, giving a less definite pitch.

**Pitch and tuning.** Doubling the frequency raises a note by an **octave**. Western music divides the octave into 12 semitones; in **equal temperament**, each semitone is a frequency ratio of 2^(1/12), about 1.0595. The international standard tuning pitch sets the A above middle C at 440 Hz. Two notes of slightly different frequency sounded together produce **beats**, a regular rise and fall in loudness at a rate equal to the difference in frequency. Musicians tune by adjusting until the beats disappear.

## The Doppler effect

When a source of sound and a listener move relative to the air, the frequency heard differs from the frequency emitted. For motion along the line between them:

`f′ = f (v + v_o) / (v − v_s)`

where v is the speed of sound, v_o is the speed of the observer **toward** the source and v_s the speed of the source **toward** the observer (use negative values for motion away). Approaching, the pitch is higher; receding, lower.

A moving source crowds its wave crests together in front and spreads them behind, changing the wavelength; a moving observer meets unchanged crests more or less often. The two motions are therefore not equivalent.

If a source travels faster than sound, the waves it emits pile up into a cone-shaped **shock wave**. The half-angle of the cone satisfies sin θ = v/v_s, and the ratio v_s/v is the **Mach number**. The pressure jump as the cone sweeps past is heard as a **sonic boom**; it is produced continuously, not only at the moment the aircraft "breaks the sound barrier".

The same effect with radio waves and light is used in radar and astronomy.

## Room acoustics

Sound in a room reaches a listener directly and also by many reflections from walls, floor, ceiling and furniture. How a room sounds depends on how those reflections behave.

When sound strikes a surface, part is reflected, part absorbed (turned to heat) and part transmitted through. The **absorption coefficient** α of a material is the fraction of incident sound energy it absorbs: close to 0 for hard, smooth surfaces such as painted concrete or glass, and approaching 1 for thick soft materials or an open window. Absorption depends on frequency: thin soft materials absorb high frequencies well but low frequencies poorly.

After a sound stops, the reflections die away over time. The **reverberation time**, RT60, is the time for the sound level to fall by 60 dB. Around 1900 the physicist Wallace Sabine, working on lecture halls at Harvard, found the relationship now called **Sabine's formula**:

`RT60 ≈ 0.161 V / A` (in seconds, with V in m³)

where V is the room's volume and A = Σ Sα is the total absorption, the sum over each surface of its area times its absorption coefficient. Big rooms with hard surfaces ring for a long time; small, soft rooms sound "dead".

The best reverberation time depends on the use. Speech needs a short one, well under a second in a classroom, so that syllables do not blur together. Orchestral music sounds full and rich with longer reverberation, often about 2 seconds in large concert halls. Designers also avoid distinct **echoes** (a single reflection arriving roughly a twentieth of a second or more after the direct sound), focusing by curved walls, and **flutter echoes** between parallel hard surfaces.

**Sound insulation**, keeping noise out, is a different problem from absorption. It needs heavy, airtight barriers: a soft foam panel that absorbs sound inside a room does little to stop it passing through a wall.

## Ultrasound

**Ultrasound** is sound above about 20 kHz. Bats and dolphins locate prey by its echoes, and ships use sonar; its best-known use is medical imaging.

A medical scanner uses a **transducer**, usually a piezoelectric crystal that vibrates when a voltage is applied and produces a voltage when vibrated. It sends short pulses, typically at frequencies from about 2 to 15 MHz, into the body, then listens for echoes. Since sound travels through soft tissue at about 1540 m/s, the scanner converts each echo's delay into a depth: depth = v × t / 2, because the pulse goes there and back. Sweeping the beam builds up an image.

Echoes arise at boundaries between tissues with different **acoustic impedance**, Z = ρv. The fraction of intensity reflected at a boundary, for sound striking it head-on, is

`R = ((Z₂ − Z₁) / (Z₂ + Z₁))²`

When the impedances are very different, almost everything is reflected. Air and soft tissue differ so much that a thin layer of air would block almost all the sound, which is why a water-based gel is spread between the transducer and the skin. The same mismatch makes ultrasound poor at imaging the lungs or through bone.

Choosing a frequency is a trade-off: higher frequencies give sharper images but are absorbed faster, so they cannot reach deep tissues.

**Doppler ultrasound** measures the frequency shift of echoes from moving blood cells to show the speed and direction of blood flow. Ultrasound does not use ionising radiation and is considered safe when used properly, which is why it is the standard method for imaging during pregnancy, although it is still used only when there is a medical reason.

## Worked examples

**Example 1: adding decibels.** Two machines each produce 80 dB at a listener. What level do they produce together? And how does the level of one change if the listener moves twice as far away (in open air)?

1. Intensity of one: 10⁻¹² × 10⁸ = 10⁻⁴ W/m². Two together: 2 × 10⁻⁴ W/m².
2. β = 10 log₁₀(2 × 10⁻⁴ / 10⁻¹²) = 10 log₁₀(2 × 10⁸) = 83.0 dB, not 160 dB.
3. Doubling distance cuts intensity by 4: change = 10 log₁₀(1/4) = −6.0 dB, so one machine gives about 74 dB.

**Example 2: from pressure to decibels.** A sound has an rms pressure amplitude of 0.20 Pa. What is its sound pressure level?

1. L = 20 log₁₀(0.20 / 20 × 10⁻⁶) = 20 log₁₀(10 000) = 20 × 4 = 80 dB.

**Example 3: a guitar string.** A string 0.65 m long has a fundamental of 110 Hz and a mass per unit length of 0.0050 kg/m.

1. Wave speed on the string: v = 2Lf₁ = 2 × 0.65 × 110 = 143 m/s.
2. Tension: T = μv² = 0.0050 × 143² = 102 N.
3. Harmonics: 220 Hz, 330 Hz, 440 Hz and so on.

**Example 4: open and closed pipes.** Find the fundamental of a 0.50 m pipe in air at 20 °C (v = 343 m/s), ignoring end corrections, when it is open at both ends and when it is closed at one end.

1. Open: f₁ = v/(2L) = 343/1.0 = 343 Hz, with harmonics 686, 1029 Hz…
2. Closed: f₁ = v/(4L) = 343/2.0 = 172 Hz (171.5 Hz), with only odd harmonics: 515, 858 Hz…

**Example 5: Doppler.** A siren of 500 Hz approaches a still listener at 30 m/s. Then, separately, a listener drives at 30 m/s toward a still 500 Hz siren. Use v = 343 m/s.

1. Moving source: f′ = 500 × 343 / (343 − 30) = 500 × 343 / 313 = 548 Hz.
2. Moving observer: f′ = 500 × (343 + 30) / 343 = 544 Hz.
3. The answers differ slightly, showing the two situations are not equivalent.

**Example 6: reverberation.** A classroom is 10 m × 8.0 m × 3.0 m. The floor is carpet (α = 0.30), the ceiling acoustic tile (α = 0.70) and the walls plaster (α = 0.05), using typical mid-frequency values.

1. V = 10 × 8.0 × 3.0 = 240 m³.
2. Wall area: 2(10 × 3.0) + 2(8.0 × 3.0) = 108 m².
3. A = 80 × 0.30 + 80 × 0.70 + 108 × 0.05 = 24 + 56 + 5.4 = 85.4 m².
4. RT60 = 0.161 × 240 / 85.4 = 0.45 s, suitable for speech. With every surface hard (α = 0.02), A = 268 × 0.02 = 5.36 m² and RT60 ≈ 7.2 s: a badly echoing room.

**Example 7: an ultrasound echo.** An echo returns 65 µs after a pulse is sent into soft tissue. How deep is the boundary, and what is the wavelength at 5.0 MHz?

1. Depth = 1540 × 65 × 10⁻⁶ / 2 = 0.050 m = 5.0 cm.
2. λ = v/f = 1540 / 5.0 × 10⁶ = 3.1 × 10⁻⁴ m, about 0.3 mm, which sets the scale of the finest detail.

## Common mistakes

- Adding decibels directly. Two 80 dB sources give 83 dB, not 160 dB.
- Thinking sound travels faster in air at higher pressure. In a gas, its speed depends on temperature.
- Expecting a closed pipe to produce all harmonics. It produces only odd ones.
- Confusing the Doppler shift with loudness. An approaching source sounds both louder and higher, but the pitch change comes from motion, the loudness change from distance.
- Thinking a sonic boom happens only once, when the aircraft passes the speed of sound. The shock cone travels with it the whole time it is supersonic.
- Using soft absorbing foam to soundproof a wall. Absorption shortens reverberation; blocking sound needs mass and airtightness.
- Believing ultrasound images by X-ray-like transmission. It works by timing echoes from boundaries between tissues.

## Key terms

- **Longitudinal wave**: a wave in which particles vibrate along the direction of travel.
- **Intensity**: power per unit area carried by a wave.
- **Decibel**: a logarithmic unit of level; +10 dB means ten times the intensity.
- **Sound pressure level**: 20 log₁₀(p/p₀) with p₀ = 20 µPa.
- **Fundamental**: the lowest frequency of a vibrating system.
- **Harmonic**: a frequency that is a whole-number multiple of the fundamental.
- **Timbre**: the tone quality of a sound, set by its mix of harmonics.
- **Beats**: periodic rise and fall in loudness when two close frequencies combine.
- **Doppler effect**: a change in observed frequency due to motion of source or observer.
- **Mach number**: a speed divided by the local speed of sound.
- **Absorption coefficient**: the fraction of sound energy a surface absorbs.
- **Reverberation time (RT60)**: the time for sound in a room to decay by 60 dB.
- **Acoustic impedance**: Z = ρv; differences in it cause reflections.

## Check yourself

1. Thunder is heard 3.0 s after the lightning is seen. Roughly how far away was the strike?
Answer: About 343 × 3.0 ≈ 1000 m, about 1 km (the light arrives almost instantly).

2. A noise rises from 85 dB(A) to 100 dB(A). By what factor has the intensity increased?
Answer: 15 dB is a factor of 10^1.5, about 32.

3. A guitarist tightens a string so that its tension is four times larger. What happens to its fundamental?
Answer: v = √(T/μ) doubles, so the frequency doubles: it rises an octave.

4. What is the frequency of the C above A = 440 Hz, three semitones higher, in equal temperament?
Answer: 440 × 2^(3/12) ≈ 523 Hz.

5. Two tuning forks of 440 Hz and 443 Hz sound together. What is heard?
Answer: A tone near 441.5 Hz whose loudness rises and falls 3 times per second (3 Hz beats).

6. What happens to a room's reverberation time if heavy curtains and soft seating are added?
Answer: Total absorption A increases, so by Sabine's formula the reverberation time falls.

7. About what fraction of sound intensity crosses from air into water head-on? (Z_air ≈ 412 kg/(m²·s), Z_water ≈ 1.48 × 10⁶ kg/(m²·s).)
Answer: Transmitted fraction = 1 − R = 4Z₁Z₂/(Z₁ + Z₂)² ≈ 0.001, only about 0.1%; nearly all is reflected.

8. Why do deep abdominal scans use lower ultrasound frequencies than scans of shallow structures?
Answer: Lower frequencies are absorbed less and reach deeper, at the cost of coarser detail.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the volume on vibrations and waves, including standing waves and the Doppler effect.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 1, chapter 17, "Sound", on intensity, decibels, standing waves in pipes, beats, the Doppler effect and shock waves.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume I, chapters 47 to 50 on sound, beats, modes and harmonics (read online; link only).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Sound pressure", "Reverberation", "Acoustic impedance" and "Medical ultrasound".
