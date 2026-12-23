---
title: Solids and Semiconductors
subject: 0533/condensed-matter-physics
order: 1
levels: [6, 7]
sources: [light-and-matter, arxiv, wikipedia-en]
further_reading: [openstax-university-physics, mit-ocw, nist-codata]
---
# Solids and Semiconductors

Condensed matter physics studies matter in which huge numbers of atoms are packed closely together: solids and liquids. It is the largest branch of physics by number of researchers, and it underlies almost all modern technology, from computer chips and solar cells to LEDs and MRI magnets. This lesson explains how atoms arrange themselves in crystals, how quantum mechanics turns atomic energy levels into energy bands, why that makes some materials conductors, some insulators and some semiconductors, how doping and junctions give us diodes and transistors, and what superconductivity is.

## Crystals: order in solids

Most solids are **crystalline**: their atoms repeat in a regular three-dimensional pattern, described by a **lattice** (a regular array of points) and a **basis** (the atoms placed at each point). The smallest repeating box is the **unit cell**, whose edge lengths are the **lattice constants**. In 1848 Auguste Bravais showed that in three dimensions there are only **14** distinct lattice types (the **Bravais lattices**), grouped into **7 crystal systems** (cubic, tetragonal, orthorhombic, hexagonal, trigonal, monoclinic and triclinic).

Some common structures:

| Structure | Description | Examples |
|---|---|---|
| face-centred cubic (FCC) | atoms at cube corners and face centres; closest packing | copper, aluminium, gold |
| body-centred cubic (BCC) | atoms at corners and one at the centre | iron at room temperature, tungsten |
| hexagonal close-packed (HCP) | stacked hexagonal layers; also closest packing | magnesium, zinc, titanium |
| diamond cubic | each atom bonded to four neighbours in a tetrahedron | diamond, silicon (a = 0.5431 nm), germanium |

Not every solid is a single crystal: window glass is **amorphous** (no long-range order), and most everyday metals are **polycrystalline** (many tiny grains).

**How we know: X-ray diffraction.** Atomic spacings are around 0.1–0.5 nm, similar to X-ray wavelengths. In 1912 Max von Laue showed that crystals diffract X-rays, and in 1913 William Henry Bragg and his son William Lawrence Bragg gave a simple rule. X-rays reflected from successive parallel planes of atoms, spacing d, reinforce each other when the extra path length 2d sin θ is a whole number of wavelengths:

`n λ = 2 d sin θ` (Bragg's law)

where θ is the angle between the beam and the planes. The angles of the bright reflections reveal the spacings and so the structure; the same method finds the structures of minerals, drugs and proteins.

## Electrons in solids: from levels to bands

Why is copper a superb conductor and diamond an excellent insulator? Quantum mechanics explains it.

An isolated atom has discrete electron energy levels. Bring two identical atoms close and each level splits into two slightly different levels, because the electrons' wave functions overlap. Bring N atoms together in a crystal and each level splits into N levels, so closely spaced (N is around 10²³) that they form a practically continuous **energy band**. Between bands lie **band gaps**: ranges of energy that no electron state in the perfect crystal can have.

Felix Bloch (1928) solved Schrödinger's equation for an electron in a periodic potential: the solutions are waves spread through the crystal, with energies in bands. Gaps open where electron waves meet a Bragg condition and are reflected by the lattice, the same physics as X-ray diffraction.

Electrons fill the available states from the lowest energy upward, two per state (one of each spin), by the Pauli exclusion principle. The energy up to which states are filled at absolute zero is the **Fermi energy** (in semiconductors, the closely related **Fermi level**). Two bands matter most:

- the **valence band**, the highest band that is completely filled at absolute zero, and
- the **conduction band**, the next band above it.

The key insight: **a completely full band cannot carry a current.** To carry current, electrons must change their states slightly (shift towards one direction of motion), which needs empty states at nearby energies. In a full band there are none.

## Conductors, insulators and semiconductors

**Metals (conductors).** The highest occupied band is only partly filled (or two bands overlap), so a tiny field can shift electrons into empty states and a current flows. Copper has about 8.5 × 10²⁸ free electrons per cubic metre and a resistivity of about 1.7 × 10⁻⁸ Ω m at room temperature. In a metal, resistance **rises** with temperature, because hotter lattice atoms vibrate more and scatter the electrons more often.

**Insulators.** The valence band is full and the gap is several electronvolts, far above the room-temperature thermal energy kT ≈ 0.026 eV, so almost no electrons cross it.

**Semiconductors.** Like insulators, but with a smaller gap, roughly 0.1 to 3 or 4 eV. Some electrons are thermally excited into the conduction band, each leaving behind an empty valence-band state, a **hole**, which acts as a positive carrier as neighbouring electrons move into it. In a pure (**intrinsic**) semiconductor, electrons and holes come in equal numbers. Silicon at 300 K has only about 10¹⁰ of each per cubic centimetre, compared with about 5 × 10²² silicon atoms per cubic centimetre. Because more carriers are excited when it is hotter, a semiconductor's resistance **falls** as temperature rises: the opposite of a metal.

| Material | Band gap at about 300 K (eV) | Notes |
|---|---|---|
| germanium | 0.66 | used in early transistors |
| silicon | 1.12 | the basis of most electronics |
| gallium arsenide | 1.42 | fast electronics, infrared LEDs, lasers |
| gallium nitride | about 3.4 | blue LEDs, power electronics |
| diamond | about 5.5 | an insulator |

The gap also sets how a material interacts with light. A photon can lift an electron across the gap only if its energy `E = hc/λ` is at least the gap energy. Silicon absorbs light with wavelengths shorter than about 1100 nm, which is why it works in solar cells and camera sensors. When an electron falls back across the gap in a "direct-gap" material such as gallium arsenide or gallium nitride, it can emit a photon with about the gap energy: the principle of the **light-emitting diode (LED)**.

## Doping: controlling semiconductors

A semiconductor's conductivity can be controlled by adding tiny, precise amounts of impurity atoms: **doping**. Each silicon atom (group 14) uses its four valence electrons in bonds to four neighbours.

- **n-type**: a group-15 atom such as phosphorus has a fifth valence electron, loosely held and easily freed. These **donors** make electrons the **majority carriers**.
- **p-type**: a group-13 atom such as boron is one electron short of a full set of bonds and easily captures one from the valence band, creating a hole. These **acceptors** make holes the majority carriers.

One phosphorus atom per ten million silicon atoms multiplies the conduction electrons about half a million times (Worked example 4). In equilibrium `n p = n_i²` at a given temperature, so adding electrons suppresses holes.

## Diodes and transistors

**The p–n junction.** Where p-type and n-type regions meet in one crystal, electrons and holes diffuse across and **recombine**, leaving a thin **depletion region** with no mobile carriers but fixed donor ions (positive, n side) and acceptor ions (negative, p side). Their field opposes further diffusion, giving a **built-in voltage** (about 0.6–0.7 V in silicon).

- **Forward bias** (p side made positive): the external voltage reduces the barrier, and current rises steeply.
- **Reverse bias** (p side negative): the barrier grows and only a tiny leakage current flows.

So the junction is a **diode**: it conducts in one direction only. Its current follows the ideal diode equation

`I = I_s (e^(V / (n V_T)) − 1)`

where I_s is a small saturation current, n is an ideality factor between 1 and 2, and `V_T = kT/q` is the thermal voltage, about 25.9 mV at 300 K. Diodes rectify alternating current into direct current. Shining light on a junction creates electron–hole pairs that the junction's field separates, producing a current: a **solar cell** or photodiode. Running current forward through a direct-gap junction produces light: an **LED**.

**The transistor.** A transistor uses a small signal to control a larger current, so it can amplify and act as a switch. The first, a point-contact device, was demonstrated at Bell Laboratories in December 1947 by John Bardeen and Walter Brattain; William Shockley soon developed the junction transistor. The three shared the 1956 Nobel Prize in Physics.

Most transistors today are **MOSFETs** (metal–oxide–semiconductor field-effect transistors), first made at Bell Labs in 1959 by Mohamed Atalla and Dawon Kahng. In an n-channel MOSFET, two n-type regions (**source** and **drain**) sit in p-type silicon, with a **gate** electrode above the gap, insulated by a very thin oxide layer. With no gate voltage, back-to-back p–n junctions block current: **off**. A positive gate voltage draws electrons to the surface, forming an n-type **channel** between source and drain: **on**.

The gate draws almost no steady current, so MOSFETs waste little power and can be made extremely small. Integrated circuits (made in 1958–1959 by Jack Kilby and Robert Noyce, separately) put many on one chip; modern processors hold billions.

## Superconductivity

In 1911 Heike Kamerlingh Onnes, who had recently liquefied helium, found that mercury's electrical resistance vanishes abruptly below about 4.2 K. This is **superconductivity**. A superconductor has two defining properties:

1. **Zero DC resistance** below a **critical temperature** T_c. Currents in superconducting rings flow for years without measurable decay.
2. **The Meissner effect** (found by Walther Meissner and Robert Ochsenfeld in 1933): a superconductor expels magnetic fields from its interior. This is more than perfect conductivity and is why a magnet can levitate above a superconductor.

Too high a temperature, field or current destroys superconductivity. **Type II** superconductors let magnetic flux in through thin quantised tubes and survive much higher fields than **type I** (mostly pure metals), which makes them useful for magnets.

**Explanation (BCS theory).** In 1957 John Bardeen, Leon Cooper and John Robert Schrieffer explained conventional superconductors. An electron slightly pulls the positive ions of the lattice together, and the extra positive charge attracts a second electron, binding them into a **Cooper pair**. Pairs behave like bosons and can all share one collective quantum state, which flows without being scattered. Breaking a pair costs a minimum energy (an energy gap), which is why small disturbances cannot create resistance. They received the 1972 Nobel Prize.

**High-temperature superconductors.** In 1986 Georg Bednorz and Alex Müller found superconductivity at about 35 K in a copper-oxide ceramic (Nobel Prize, 1987). Within a year, yttrium barium copper oxide (YBCO) was found to superconduct at about 92 K, above the 77 K boiling point of cheap liquid nitrogen. Since 1993, mercury-based copper oxides have held the record at normal pressure, about 133–135 K. Some hydrogen-rich compounds superconduct at higher temperatures but only under pressures of over a million atmospheres. How copper-oxide superconductors work is still not fully understood. Claims of room-temperature superconductivity at normal pressure have appeared (a widely publicised one in 2023), but none had been confirmed by independent groups as of 2025.

**Uses.** Superconducting niobium–titanium magnets, cooled by liquid helium, power most MRI scanners and accelerators such as CERN's Large Hadron Collider; **SQUIDs** measure extremely weak magnetic fields; and many quantum computers use superconducting circuits.

## Worked examples

**Example 1: Bragg diffraction from silicon.** Copper Kα X-rays (λ = 0.15406 nm) strike silicon, whose (111) planes are spaced d = a/√3 with a = 0.5431 nm. At what angle is the first-order (n = 1) reflection?

1. d = 0.5431 / √3 ≈ 0.31356 nm.
2. sin θ = nλ / 2d = 0.15406 / (2 × 0.31356) ≈ 0.2457.
3. θ ≈ 14.22°, so a diffractometer, which measures 2θ, shows a peak near 28.44°.

**Example 2: band gaps and light.** Find the longest wavelength each material can absorb, using λ = hc/E, with hc ≈ 1240 eV nm.

1. Silicon (1.12 eV): λ ≈ 1240 / 1.12 ≈ 1107 nm (near infrared).
2. Gallium arsenide (1.42 eV): λ ≈ 873 nm.
3. Gallium nitride (3.4 eV): λ ≈ 365 nm (near ultraviolet). An LED emits at roughly these wavelengths: gallium nitride-based LEDs (adjusted with indium) give blue light.

**Example 3: drift speed in a copper wire.** A current of 1.0 A flows in a copper wire with cross-section 1.0 mm². Copper has n = 8.5 × 10²⁸ free electrons per m³. Find the drift speed.

1. I = n A v e, so v = I / (n A e).
2. v = 1.0 / (8.5 × 10²⁸ × 1.0 × 10⁻⁶ × 1.602 × 10⁻¹⁹) ≈ 7.3 × 10⁻⁵ m/s, under a tenth of a millimetre per second.
3. Signals travel far faster: the field that pushes the electrons spreads along the wire at a large fraction of light speed.

**Example 4: doping silicon.** Silicon has 5.0 × 10²² atoms/cm³ and n_i ≈ 1.0 × 10¹⁰ cm⁻³ at 300 K. Phosphorus is added at one atom per 10⁷ silicon atoms. Find the electron and hole concentrations.

1. Donor concentration: 5.0 × 10²² / 10⁷ = 5.0 × 10¹⁵ cm⁻³; all are ionised at room temperature, so n ≈ 5.0 × 10¹⁵ cm⁻³.
2. Compared with pure silicon: 5.0 × 10¹⁵ / 1.0 × 10¹⁰ = 500 000 times more electrons.
3. Holes: p = n_i² / n = (1.0 × 10¹⁰)² / 5.0 × 10¹⁵ = 2.0 × 10⁴ cm⁻³, far fewer than in pure silicon.

**Example 5: the diode's exponential.** For an ideal diode (n = 1) at 300 K, how much must the forward voltage rise to multiply the current by 10?

1. V_T = kT/q = 1.381 × 10⁻²³ × 300 / 1.602 × 10⁻¹⁹ ≈ 0.02585 V.
2. For a tenfold rise, e^(ΔV/V_T) = 10, so ΔV = V_T ln 10 ≈ 0.02585 × 2.303 ≈ 0.0595 V, about 60 mV.

## Common mistakes

- Thinking that holes are positrons or missing atoms. A hole is a missing electron in the valence band, which moves like a positive carrier.
- Believing doping adds a net charge to the crystal. Each donor's freed electron is balanced by the donor's positive ion; the material stays neutral.
- Expecting semiconductors to behave like metals with temperature. Their resistance falls on heating; a metal's rises.
- Thinking a full band conducts because it has lots of electrons. With no empty nearby states, a full band carries no net current.
- Thinking electrons in a wire race along at high speed carrying the signal. Their drift is very slow; the field propagates quickly.
- Treating a superconductor as merely a very good conductor. The Meissner effect shows it is a distinct state of matter.
- Treating unverified room-temperature superconductivity claims as established.

## Key terms

- **Bragg's law**: nλ = 2d sin θ, the condition for strong diffraction from crystal planes.
- **Energy band**: a nearly continuous range of allowed electron energies in a solid.
- **Band gap**: a range of energies with no allowed electron states.
- **Valence band / conduction band**: the highest filled band and the next band above it.
- **Fermi energy**: the energy up to which electron states are filled at absolute zero.
- **Hole**: an empty valence-band state that acts as a positive charge carrier.
- **Donor / acceptor**: dopants that supply electrons (n-type) or holes (p-type).
- **p–n junction**: the boundary between p-type and n-type regions, the basis of diodes.
- **Depletion region**: the carrier-free zone at a junction, containing fixed ion charges.
- **MOSFET**: a transistor in which a gate voltage creates or removes a conducting channel.
- **Superconductivity**: zero resistance and magnetic field expulsion below a critical temperature.
- **Cooper pair**: a bound pair of electrons responsible for conventional superconductivity.

## Check yourself

1. Why does diamond insulate while silicon, with the same crystal structure, is a semiconductor?
Answer: Diamond's band gap (about 5.5 eV) is far larger than thermal energy, so almost no electrons are excited; silicon's 1.12 eV gap allows a small number to be excited.

2. Arsenic is added to germanium. What type of semiconductor results, and what are the majority carriers?
Answer: Arsenic is group 15, a donor, so the result is n-type with electrons as majority carriers.

3. A semiconductor has n = 10¹⁶ cm⁻³ and n_i = 10¹⁰ cm⁻³. What is the hole concentration?
Answer: p = n_i²/n = 10²⁰/10¹⁶ = 10⁴ cm⁻³.

4. What is the minimum photon energy and the maximum wavelength that a gallium arsenide solar cell can use?
Answer: The gap energy, 1.42 eV, corresponding to about 873 nm.

5. Why does a diode barely conduct in reverse bias?
Answer: Reverse bias widens the depletion region and raises the barrier, so majority carriers cannot cross; only a tiny current of minority carriers flows.

6. In an n-channel MOSFET, what does a positive gate voltage do?
Answer: It attracts electrons to the surface under the gate, forming an n-type channel that connects source and drain, so current flows.

7. Why was YBCO's discovery in 1987 so important for applications?
Answer: Its critical temperature (about 92 K) is above the boiling point of liquid nitrogen (77 K), which is far cheaper and easier to use than liquid helium.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the chapters on electricity, quantum physics and the Pauli exclusion principle.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 3, chapter 9, "Condensed Matter Physics", on crystal structures, band theory, semiconductors, doping and superconductivity.
- [MIT OpenCourseWare](https://ocw.mit.edu): introductory courses on solid-state physics and on microelectronic devices and circuits.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): values of h, c, k and e used in the examples.
- [arXiv preprints](https://arxiv.org): the cond-mat section, where new results on superconductors and semiconductors appear (read new claims critically until independently confirmed).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Electronic band structure", "p–n junction", "MOSFET" and "BCS theory".
