---
title: Foundations of Quantum Mechanics
subject: 0533/quantum-mechanics
order: 1
levels: [6, 7]
sources: [light-and-matter, wikipedia-en]
further_reading: [openstax-university-physics, mit-ocw, feynman-lectures, nist-codata]
---
# Foundations of Quantum Mechanics

Quantum mechanics is the physics of the very small: electrons, atoms, molecules and light. It grew in the 1920s from experiments classical physics could not explain. This lesson builds the core ideas step by step: light arriving in packets, matter behaving as waves, the wavefunction and what it means, the Schrödinger equation, the particle in a box solved in full, the uncertainty principle, and finally the puzzle of measurement and the main ways physicists interpret it. Every transistor, laser and LED depends on these ideas.

## Light comes in packets: the photoelectric effect

By 1900 light was firmly understood as an electromagnetic wave. Yet when light shines on a clean metal surface and knocks electrons out, experiments showed three facts that waves could not explain:

1. Below a certain **threshold frequency** no electrons come out at all, however bright the light.
2. Above the threshold, electrons come out immediately, even in very dim light, with no delay while energy "builds up".
3. The maximum kinetic energy of the electrons depends on the light's frequency, not its brightness. Brighter light gives more electrons, not faster ones.

In 1905 Albert Einstein proposed that light itself is made of packets of energy, later called **photons**, each carrying

`E = h f`

where f is the frequency and h is the Planck constant. Since the 2019 redefinition of the SI units, h is fixed exactly at 6.626 070 15 × 10⁻³⁴ J s (NIST CODATA). An electron absorbs one whole photon or none. Freeing it from the metal costs at least the **work function** φ, so the fastest electrons leave with

`KE_max = h f − φ`

If h f is less than φ, no single photon can free an electron, which explains the threshold. Brightness means more photons per second, hence more electrons, but not more energy per electron. Robert Millikan's careful measurements in the following decade confirmed the straight-line relation between KE_max and f, and Einstein's Nobel Prize in Physics (for 1921) cited this work.

Atomic energies are given in electronvolts: 1 eV = 1.602 176 634 × 10⁻¹⁹ J (exact). Since h c ≈ 1239.84 eV nm, a photon of wavelength λ nanometres has energy about 1240/λ eV; visible photons carry roughly 1.8 to 3.1 eV.

## Matter behaves as waves

If light, a wave, can act like a particle, can particles act like waves? In 1924 Louis de Broglie proposed that any particle with momentum p has a wavelength

`λ = h / p`

For a thrown ball the wavelength is around 10⁻³⁴ m, far too small to matter. For an electron accelerated through 100 volts it is about 0.12 nm, similar to the spacing of atoms in a crystal. In 1927 Clinton Davisson and Lester Germer, working with a nickel crystal, and independently George Paget Thomson, observed electrons diffracting just as X-rays do. Davisson and Thomson shared the 1937 Nobel Prize for it.

The clearest demonstration is the **double-slit experiment** done one particle at a time. Send electrons (or photons, or even large molecules) through two narrow slits towards a screen, so slowly that only one is in the apparatus at any moment. Each arrives as a single dot at one place, like a particle. But as thousands of dots build up, they form an interference pattern of bright and dark bands, like a wave passing through both slits. If you add a detector to find out which slit each electron went through, the pattern disappears and you get two plain bands.

This is **wave–particle duality**. The electron is neither a ball nor a ripple but a quantum object: a wave describes the probabilities, while each detection is a single localised event.

## The wavefunction and probability

Quantum mechanics describes a particle by a **wavefunction**, written ψ (psi). For one particle moving along a line, ψ(x, t) is a complex number at each point x and time t. On its own ψ is not directly measurable. Its meaning was supplied by Max Born in 1926, and is now called the **Born rule**:

`probability of finding the particle between x and x + dx = |ψ(x, t)|² dx`

Here |ψ|² is the squared magnitude of the complex number. Because the particle must be somewhere, the probabilities add up to one:

`∫ |ψ|² dx = 1` (over all x)

A wavefunction that obeys this is called **normalised**.

Three features set this apart from ordinary probability:

- **Superposition.** If ψ₁ and ψ₂ are allowed states, so is any combination a ψ₁ + b ψ₂, such as "through slit 1" plus "through slit 2".
- **Amplitudes add, then square.** |ψ₁ + ψ₂|² contains cross terms that can be positive or negative: the interference fringes.
- **Observables are operators.** Measurable quantities such as momentum and energy correspond to mathematical operations on ψ. Momentum along x is represented by p̂ = −iħ ∂/∂x, where ħ = h/2π ≈ 1.054 571 817 × 10⁻³⁴ J s.

## The Schrödinger equation

In 1926 Erwin Schrödinger wrote the equation that tells how a wavefunction changes in time. For a particle of mass m moving in one dimension in a potential energy U(x):

`iħ ∂ψ/∂t = −(ħ²/2m) ∂²ψ/∂x² + U(x) ψ`

Read the right-hand side as "kinetic plus potential energy acting on ψ". It plays the role of F = m a: given the starting state and the forces, it predicts the future wavefunction, and hence probabilities.

Many important states have a definite energy E. For these, the time part separates off as a simple rotating phase, ψ(x, t) = φ(x) e^(−iEt/ħ), and φ(x) obeys the **time-independent Schrödinger equation**:

`−(ħ²/2m) d²φ/dx² + U(x) φ = E φ`

When a particle is confined, by a box, a spring or a nucleus, this equation has acceptable solutions only for certain energies. **Quantisation of energy** comes out of the mathematics, just as a guitar string with fixed ends vibrates only at certain frequencies.

## The particle in a box

The simplest confined system is a particle trapped between two perfectly hard walls at x = 0 and x = L. Inside, U = 0; the walls are infinitely high, so ψ must be zero at and beyond them.

**Step 1: solve inside.** With U = 0 the equation becomes d²φ/dx² = −k² φ, with k² = 2mE/ħ². Its solutions are sine and cosine waves: φ = A sin(kx) + B cos(kx).

**Step 2: apply the walls.** φ(0) = 0 forces B = 0. φ(L) = 0 forces sin(kL) = 0, so kL = nπ with n = 1, 2, 3, ... (n = 0 would give φ = 0 everywhere, meaning no particle).

**Step 3: read off the energies.** Since E = ħ²k²/2m and k = nπ/L,

`E_n = n² h² / (8 m L²)`  (n = 1, 2, 3, ...)

**Step 4: normalise.** Requiring ∫|φ|² dx = 1 over 0 to L gives A = √(2/L), so

`φ_n(x) = √(2/L) sin(nπx/L)`

What this tells us:

| Feature | Classical ball in a box | Quantum particle in a box |
|---|---|---|
| Allowed energies | any value, including zero | only E₁, 4E₁, 9E₁, 16E₁, ... |
| Lowest energy | zero (ball at rest) | E₁ > 0, the **zero-point energy** |
| Where it is found | equally likely anywhere | follows sin², with **nodes** where it is never found |
| Effect of a smaller box | none on allowed energies | energies rise as 1/L² |

The 1/L² rule matters in practice: quantum dots, tiny semiconductor crystals used in some displays, emit bluer light the smaller they are. The box model is crude for a real dot but captures the trend.

## The uncertainty principle

In 1927 Werner Heisenberg showed that quantum mechanics sets a limit on how sharply position and momentum can both be defined:

`Δx Δp ≥ ħ / 2`

Here Δx and Δp are the standard deviations (spreads) of position and momentum measurements made on many identically prepared particles.

Why? A wave with one exact wavelength, and so exact momentum p = h/λ, goes on for ever, so its position is undefined. A wave packet confined to a small region needs many wavelengths added together, which spreads the momentum. This is a property of waves, and so of quantum states, not of clumsy instruments.

Consequences:

- **Zero-point energy.** A confined particle cannot sit perfectly still, because Δx small forces Δp large. This is why the particle in a box has E₁ > 0, and why liquid helium does not freeze at normal pressure even near absolute zero.
- **Atomic size.** An electron squeezed too close to the nucleus would have a huge momentum spread and so a huge kinetic energy. The balance between this and electrical attraction sets the size of atoms, about 10⁻¹⁰ m.
- **A related energy–time relation**, ΔE Δt ≳ ħ/2, links a state's lifetime to the spread of its energy, so short-lived excited states give slightly broadened spectral lines.

## Measurement and interpretations

The Schrödinger equation changes ψ smoothly and predictably. Yet every measurement gives one definite result: a dot on the screen here, not a smear. In the standard textbook account, measuring an observable gives one of its allowed values, with probability given by the Born rule, and immediately afterwards the state is the one matching that result. This sudden change is often called **collapse** of the wavefunction.

Everyone agrees on how to calculate the predictions, which have passed every test so far. What is disputed is what the mathematics says about reality, and what counts as a "measurement": the **measurement problem**. The main proposals, as their supporters present them, with the usual criticisms:

- **Copenhagen-style views** (associated with Niels Bohr and Heisenberg). Supporters say ψ is a tool for predicting the outcomes of experiments, and asking what the electron "really does" between measurements goes beyond physics. Critics say it leaves the line between quantum system and classical apparatus vague.
- **Many-worlds** (Hugh Everett, 1957). Supporters say there is no collapse: the wavefunction always obeys the Schrödinger equation, and a measurement makes it branch so that each outcome occurs in some branch. Critics ask how probabilities make sense when every outcome happens.
- **Pilot-wave (de Broglie–Bohm) theory.** Supporters say particles always have definite positions, guided by the wavefunction, and randomness reflects ignorance of starting positions. Critics note that it is explicitly non-local and hard to extend to relativistic quantum field theory.
- **Objective collapse theories** (such as the Ghirardi–Rimini–Weber model). Supporters say collapse is a real physical process, very rare for single particles but rapid for large objects. Unlike the others, these predict small deviations from standard quantum mechanics; critics note that none has been seen so far.
- **Information-based views**, such as QBism, treat ψ as an agent's knowledge or beliefs. Critics ask what, then, the theory says about the world itself.

A widely accepted ingredient is **decoherence**: when a quantum system interacts with its surroundings, the phase relations behind interference leak into the environment, so large objects behave classically for all practical purposes. Most physicists agree this does not on its own explain why one particular outcome occurs. The question remains open.

## Worked examples

**Example 1: the photoelectric effect.** Ultraviolet light of wavelength 250 nm falls on a metal with work function 2.30 eV. Find the maximum kinetic energy of the electrons and the threshold wavelength.

1. Photon energy: E = h c / λ = 1239.84 / 250 = 4.96 eV.
2. KE_max = 4.96 − 2.30 = 2.66 eV (4.26 × 10⁻¹⁹ J).
3. Threshold: h c / λ₀ = φ, so λ₀ = 1239.84 / 2.30 ≈ 539 nm. Light of longer wavelength (yellow, red) ejects no electrons from this metal.

**Example 2: an electron's de Broglie wavelength.** An electron is accelerated from rest through 100 V. Find its wavelength.

1. Kinetic energy: 100 eV = 1.602 × 10⁻¹⁷ J.
2. Momentum: p = √(2 m KE) = √(2 × 9.109 × 10⁻³¹ × 1.602 × 10⁻¹⁷) = 5.40 × 10⁻²⁴ kg m/s.
3. λ = h / p = 6.626 × 10⁻³⁴ / 5.40 × 10⁻²⁴ = 1.23 × 10⁻¹⁰ m = 0.123 nm.

**Example 3: an electron in a 1.0 nm box.** Find the three lowest energies and the wavelength of light emitted when the electron drops from n = 2 to n = 1.

1. E₁ = h² / (8 m L²) = (6.626 × 10⁻³⁴)² / (8 × 9.109 × 10⁻³¹ × (1.0 × 10⁻⁹)²) = 6.02 × 10⁻²⁰ J = 0.376 eV.
2. E₂ = 4E₁ = 1.50 eV; E₃ = 9E₁ = 3.38 eV.
3. Photon energy for 2 → 1: 1.50 − 0.376 = 1.13 eV.
4. λ = 1239.84 / 1.13 ≈ 1100 nm, in the near infrared.
5. Shrink the box to 0.1 nm (atom-sized) and every energy grows 100 times: E₁ ≈ 37.6 eV. Confining an electron to atomic size costs tens of eV, the same order as atomic binding energies.

**Example 4: where is the particle?** For the ground state of a box of length L, what is the probability of finding the particle in the middle third, between L/3 and 2L/3?

1. P = ∫ (2/L) sin²(πx/L) dx from L/3 to 2L/3.
2. Use sin²θ = (1 − cos 2θ)/2. The integral becomes 1/3 − (1/2π)[sin(4π/3) − sin(2π/3)].
3. sin(4π/3) − sin(2π/3) = −0.866 − 0.866 = −1.732, so P = 0.333 + 1.732/6.283 = 0.333 + 0.276 = 0.609.
4. A classical ball would be found there one-third of the time. The quantum particle prefers the middle; in the n = 2 state, with a node at the centre, the answer is only about 0.196.

**Example 5: the uncertainty principle.** An electron is confined to a region 0.10 nm wide (Δx = 1.0 × 10⁻¹⁰ m). What is the smallest possible spread in its velocity?

1. Δp ≥ ħ / (2Δx) = 1.0546 × 10⁻³⁴ / (2 × 1.0 × 10⁻¹⁰) = 5.27 × 10⁻²⁵ kg m/s.
2. Δv = Δp / m = 5.27 × 10⁻²⁵ / 9.109 × 10⁻³¹ ≈ 5.8 × 10⁵ m/s.
3. A kinetic energy (Δp)²/2m of about 0.95 eV goes with this. Confinement alone forces motion.
4. For a 1.0 g bead confined to 1.0 µm, Δv ≥ 5.3 × 10⁻²⁶ m/s, utterly unmeasurable. Uncertainty matters for electrons, not for beads.

## Common mistakes

- Thinking brighter light makes photoelectrons faster. It makes more of them; frequency sets their maximum energy.
- Picturing the wavefunction as a physical wave of matter, or |ψ|² as the electron being "smeared out". In the standard account it gives the probability of where a measurement finds the whole electron.
- Forgetting to square: probabilities come from |ψ|², and amplitudes add before squaring, which is where interference comes from.
- Treating the uncertainty principle as a limit of measuring instruments. It is a property of quantum states themselves.
- Writing the particle-in-a-box ground state as n = 0. The lowest state is n = 1 with non-zero energy.
- Saying "observation by a conscious person" causes collapse as if it were established. Interpretations differ, and none is experimentally confirmed over the others.
- Mixing h and ħ. ħ = h/2π; check which one a formula needs.

## Key terms

- **Photon**: a quantum of light with energy E = h f.
- **Work function**: the minimum energy needed to free an electron from a surface.
- **De Broglie wavelength**: λ = h/p, the wavelength associated with a particle of momentum p.
- **Wavefunction (ψ)**: the mathematical object describing a quantum state; |ψ|² gives probability density.
- **Born rule**: the rule that measurement probabilities equal the squared magnitude of the wavefunction (or amplitude).
- **Schrödinger equation**: the equation governing how ψ changes with time.
- **Zero-point energy**: the lowest possible energy of a confined quantum system, always above the bottom of the potential.
- **Uncertainty principle**: Δx Δp ≥ ħ/2.
- **Measurement problem**: the unresolved question of how and why a measurement yields a single definite outcome.
- **Decoherence**: the loss of interference effects when a quantum system becomes entangled with its environment.

## Check yourself

1. Light of wavelength 500 nm shines on a metal whose work function is 2.0 eV. Are electrons emitted, and with what maximum energy?
Answer: Photon energy is 1240/500 ≈ 2.48 eV, above 2.0 eV, so yes; KE_max ≈ 0.48 eV.

2. If an electron's speed doubles (non-relativistically), what happens to its de Broglie wavelength?
Answer: Momentum doubles, so the wavelength halves.

3. A particle in a box has ground-state energy 2.0 eV. What are E₂ and E₃?
Answer: E₂ = 4 × 2.0 = 8.0 eV and E₃ = 9 × 2.0 = 18 eV.

4. If the box width is doubled, what happens to the ground-state energy?
Answer: E ∝ 1/L², so it falls to a quarter.

5. In the double-slit experiment, what happens to the interference pattern if you reliably detect which slit each electron passes through, and why?
Answer: The pattern disappears, because the which-path information destroys the superposition of the two paths, so their amplitudes no longer interfere.

6. Why can a confined electron never have exactly zero kinetic energy?
Answer: A finite Δx forces Δp ≥ ħ/(2Δx) > 0, so the momentum, and hence kinetic energy, cannot be exactly zero.

7. Name one interpretation of quantum mechanics that predicts results different from standard quantum mechanics, and one that does not.
Answer: Objective collapse models predict small deviations; many-worlds and pilot-wave theory reproduce standard predictions.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the chapters on quantum physics, on photons, matter waves, the wavefunction and the uncertainty principle.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 3, chapters on photons and matter waves and on quantum mechanics, including the particle in a box.
- [MIT OpenCourseWare](https://ocw.mit.edu): introductory quantum physics courses (8.04 and 8.05) with lecture notes and problem sets.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume III, chapter 1, a famous discussion of the double-slit experiment with electrons (read online; link only).
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): values of h, ħ, e and the electron mass used in this lesson.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Photoelectric effect", "Particle in a box" and "Interpretations of quantum mechanics".
