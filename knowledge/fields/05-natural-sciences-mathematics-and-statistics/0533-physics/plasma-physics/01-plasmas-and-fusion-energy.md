---
title: Plasmas and Fusion Energy
subject: 0533/plasma-physics
order: 1
levels: [6, 7]
sources: [nasa, light-and-matter, wikipedia-en]
further_reading: [openstax-university-physics, mit-ocw, nist-codata]
---
# Plasmas and Fusion Energy

A plasma is a gas in which a significant share of the atoms have lost electrons, so that it is a mixture of free electrons and positive ions. Plasmas fill the stars, the solar wind and much of the space between them, and on Earth they appear in lightning, neon signs, welding arcs and the upper atmosphere. Plasma physics is also the science behind the effort to generate electricity from nuclear fusion. This lesson explains what makes a plasma different from an ordinary gas, introduces the Debye length and plasma frequency, shows how magnetic fields can hold a plasma, describes tokamaks, stellarators and laser-driven inertial fusion (including the first laboratory ignition in December 2022), and looks at the Sun as a natural plasma laboratory.

## What a plasma is

Heat a gas enough, or expose it to strong radiation or electric fields, and electrons are knocked off atoms, giving **ionised gas**; Irving Langmuir named it **plasma** in 1928. It is often called the fourth state of matter, though the change from gas is gradual. What makes it a plasma is **collective** behaviour: each charged particle feels the long-range electric and magnetic forces of very many others at once, so the plasma responds to fields, carries currents and supports many kinds of waves. Three conditions are usually given:

1. **Quasineutrality**: the plasma is much larger than the Debye length (below), so overall its charges balance almost exactly.
2. **Many particles in a Debye sphere**, so the collective behaviour is smooth and statistical.
3. **Collective effects beat collisions**: the plasma oscillates many times between collisions with neutral atoms.

Plasma physicists often measure temperature in **electronvolts**: a temperature T "in eV" means kT = that energy. 1 eV corresponds to about 11 600 K, so 10 keV is about 116 million K.

| Plasma | Electron density (per m³) | Electron temperature |
|---|---|---|
| Earth's ionosphere (daytime peak) | about 10¹² | about 0.1 eV |
| fluorescent lamp | about 10¹⁷ | about 1 eV |
| solar corona | about 10¹⁴–10¹⁵ | about 100 eV (1–2 million K) |
| tokamak core | about 10²⁰ | 10–20 keV |
| Sun's core | about 10³² | about 1.3 keV (15 million K) |

## Debye shielding and the plasma frequency

**The Debye length.** An extra positive charge in a plasma attracts a cloud of electrons that cancels its field at a distance; thermal motion keeps the cloud from collapsing. The shielding distance is the **Debye length**:

`λ_D = √(ε₀ k T_e / (n e²))`

where T_e is the electron temperature and n the electron density. Hotter plasma shields less well; denser plasma shields better.

The number of electrons in a sphere of radius λ_D is `N_D = (4/3) π n λ_D³`. For a true plasma, N_D is much greater than 1.

**The plasma frequency.** Electrons displaced relative to the ions are pulled back, overshoot and oscillate at the **electron plasma frequency**:

`ω_pe = √(n e² / (ε₀ m_e))`, or in hertz, `f_pe ≈ 8.98 √n` Hz (n in per cubic metre)

Electromagnetic waves below this frequency are reflected. That is why short-wave radio can bounce off the ionosphere around the Earth, while FM, TV and satellite signals pass straight through.

## Charged particles in magnetic fields

A charged particle in a magnetic field B feels `F = q v × B`, perpendicular to its velocity, so motion across the field becomes a circle while motion along it is unaffected: particles **spiral along field lines**, with the **Larmor radius**

`r_L = m v⊥ / (|q| B)`

and the circling (cyclotron) frequency is `ω_c = |q| B / m`, independent of speed.

This is the idea of **magnetic confinement**: particles cannot easily cross field lines. The complications:

- Particles escape along field lines; a field that strengthens at both ends (a **magnetic mirror**) reflects many, but not all.
- In curved or non-uniform fields the spiralling centres **drift** across the field. In a simple ring-shaped field, electrons and ions drift opposite ways, and the resulting electric field pushes the whole plasma outward.
- **Instabilities** and turbulence carry heat out much faster than collisions alone.

Nature uses magnetic trapping too: Earth's magnetic field holds the Van Allen radiation belts, and particles guided down its field lines near the poles excite the **aurora**.

## Why fusion needs plasma

Fusion joins light nuclei into heavier ones, releasing energy (see the stars lesson). The most practical reaction for power plants fuses the hydrogen isotopes deuterium (D) and tritium (T):

`D + T → ⁴He (3.5 MeV) + n (14.1 MeV)`, total 17.6 MeV

Nuclei repel electrically, so they must collide fast to get close (quantum tunnelling helps). A power plant needs roughly 10–20 keV, around 100–200 million K (ITER is designed for 150 million °C), far hotter than the Sun's core, which manages at 15 million K only because it is enormously dense and has billions of years. The fuel is then fully ionised and must not touch any wall.

What matters is the **density** n, the **temperature** T and the **energy confinement time** τ_E (how long the plasma would take to lose its energy if heating stopped). John Lawson showed in 1955 that fusion heating must outpace losses. For D–T fuel, self-heating by the alpha particles (helium nuclei) is enough to keep the plasma hot when the **triple product** reaches roughly

`n T τ_E ≳ 3 × 10²¹ keV s / m³`

This point is called **ignition**. The gain **Q** is fusion power out divided by heating power put into the plasma; Q = 1 is "scientific breakeven". Both ignore the far larger electricity used to run the machine.

The uncharged neutrons carry 80 % of the D–T energy out of the magnetic field into a surrounding **blanket**, where their heat could drive turbines and reactions with lithium could breed new tritium (rare in nature). Neutron damage to materials and tritium breeding are major engineering challenges.

## Magnetic confinement: tokamaks and stellarators

A straight field leaks at the ends, so field lines are bent into a closed ring (a **torus**). A purely ring-shaped field causes the outward drift described above, so the field lines are given a **twist**, winding around the torus both ways, so that drifts cancel on average.

**Tokamaks** were developed in the Soviet Union in the 1950s and 1960s (the name is a Russian acronym). External coils make a strong ring-shaped field, and a large current driven through the plasma itself adds the twist. Results from the T-3 tokamak, announced in 1968 and confirmed by British scientists in 1969, made tokamaks the leading approach.

- **JET** (Joint European Torus, in the UK) was the largest operating tokamak for decades. In its final deuterium–tritium experiments, results announced in February 2024, it produced a record 69 MJ of fusion energy in a single pulse, sustaining high fusion power for about 5 seconds and using only 0.2 mg of fuel. JET ended its scientific operations at the end of December 2023.
- **ITER**, under construction at Cadarache in southern France by an international partnership, is designed to produce ten times more fusion power than the heating power put into the plasma (Q = 10). Its 2024 revised schedule plans the start of research operations in 2034 and deuterium–tritium operation from 2039.

The plasma current is a weakness too: it can be disrupted suddenly, dumping energy onto the walls, and is usually driven in pulses.

**Stellarators**, proposed by Lyman Spitzer at Princeton in 1951, get the whole twist from intricately shaped external coils, so they need no large plasma current and can in principle run continuously. The price is complex three-dimensional coils, now practical thanks to computer optimisation. **Wendelstein 7-X** in Greifswald, Germany, started operation in 2015; in its campaign ending in May 2025 it set a world record for the fusion triple product in long plasma pulses, sustained for 43 seconds.

## Inertial confinement and the NIF ignition result

Instead of holding a plasma for seconds, **inertial confinement fusion** compresses and heats a tiny fuel pellet so quickly that it fuses before it has time to fly apart: confinement by its own inertia, for about a billionth of a second.

At the **National Ignition Facility (NIF)** at Lawrence Livermore National Laboratory in California, 192 laser beams heat the inside of a small gold cylinder, the **hohlraum**, which emits intense X-rays. These blast the outer layer off a peppercorn-sized capsule of frozen D–T fuel; like a rocket's exhaust, this drives the rest inward, squeezing and heating the centre until it fuses (**indirect drive**).

On **5 December 2022** (announced on 13 December 2022), NIF achieved **ignition** in the sense used for laser fusion: a shot delivered 2.05 MJ of laser energy to the target and produced 3.15 MJ of fusion energy, the first time a laboratory fusion experiment released more energy than was delivered to the fuel. The **target gain** was about 1.5. Later shots did better; on 7 April 2025 NIF reported 8.6 MJ from 2.08 MJ of laser energy, a target gain of about 4.1.

This is a scientific milestone, not net electricity: NIF's inefficient lasers draw roughly 300 MJ from the grid per shot (as reported in 2022), and it fires only a few shots a day. A power plant would need far more efficient lasers, higher gain, and cheap targets fired several times per second.

## The Sun's plasma

The Sun is a ball of plasma held together by gravity: the most familiar example of **gravitational confinement**.

- **Core**: about 15 million K, where fusion releases the Sun's energy.
- **Photosphere** (the visible surface): about 5500 °C, with convection cells and sunspots, cooler regions where strong magnetic fields block the flow of heat.
- **Corona**: the thin outer atmosphere, 1 to 2 million K or more. Why it is hundreds of times hotter than the surface is the long-standing **coronal heating problem**; leading ideas involve magnetic waves and many small reconnection events.
- **Solar wind**: plasma streaming outward from the corona at hundreds of kilometres per second, filling the Solar System.

Because the solar plasma conducts so well, magnetic field lines are "frozen in" and move with it. Twisted fields store energy that **magnetic reconnection** releases suddenly in **solar flares** and **coronal mass ejections**; reaching Earth, these cause **geomagnetic storms**, with strong aurorae and, at worst, damage to satellites and power grids (**space weather**). NASA's Parker Solar Probe, launched in 2018, flies through the corona itself; on 24 December 2024 it passed about 6.1 million km from the Sun's surface, the closest approach of any spacecraft.

## Worked examples

**Example 1: Debye length in a tokamak.** Find λ_D and N_D for T_e = 10 keV and n = 1.0 × 10²⁰ m⁻³.

1. kT_e = 10⁴ eV × 1.602 × 10⁻¹⁹ J/eV = 1.602 × 10⁻¹⁵ J.
2. λ_D = √(8.854 × 10⁻¹² × 1.602 × 10⁻¹⁵ / (10²⁰ × (1.602 × 10⁻¹⁹)²)) ≈ 7.4 × 10⁻⁵ m, about 0.07 mm.
3. N_D = (4/3)π × 10²⁰ × (7.43 × 10⁻⁵)³ ≈ 1.7 × 10⁸ (about 170 million). A tokamak plasma metres across is a very good plasma.

**Example 2: the ionosphere as a mirror.** The ionosphere's peak electron density is about 1.0 × 10¹² m⁻³. Which radio frequencies does it reflect (at vertical incidence)?

1. f_pe ≈ 8.98 √n = 8.98 × 10⁶ Hz ≈ 9.0 MHz.
2. Signals below about 9 MHz going straight up are reflected; higher frequencies pass through to space (oblique signals can be reflected at somewhat higher frequencies).

**Example 3: sharing the D–T energy.** Using atomic masses D = 2.014102 u, T = 3.016049 u, ⁴He = 4.002603 u and n = 1.008665 u (1 u = 931.494 MeV), find the energy released and how it splits.

1. Mass lost: 2.014102 + 3.016049 − 4.002603 − 1.008665 = 0.018883 u.
2. Energy: 0.018883 × 931.494 ≈ 17.59 MeV.
3. The products fly apart with equal and opposite momenta, so kinetic energies are inversely proportional to mass. The neutron gets 17.59 × 4.0026 / (4.0026 + 1.0087) ≈ 14.05 MeV; the helium nucleus 17.59 − 14.05 ≈ 3.54 MeV.

**Example 4: NIF gains.** Compute the target gain for the 2022 and April 2025 shots, and compare the 2022 yield with the grid energy.

1. 2022: 3.15 / 2.05 ≈ 1.54.
2. 2025: 8.6 / 2.08 ≈ 4.13.
3. 2022 yield against about 300 MJ from the grid: 3.15 / 300 ≈ 0.01, about 1 %.

**Example 5: Larmor radii.** Find the gyroradius of a 10 keV proton and a 10 keV electron moving across a 5.0 T field.

1. Proton speed: v = √(2E/m) = √(2 × 1.602 × 10⁻¹⁵ / 1.673 × 10⁻²⁷) ≈ 1.38 × 10⁶ m/s.
2. r_L = m v / (e B) = 1.673 × 10⁻²⁷ × 1.38 × 10⁶ / (1.602 × 10⁻¹⁹ × 5.0) ≈ 2.9 × 10⁻³ m, about 3 mm.
3. The same calculation for an electron gives about 0.07 mm. Both are tiny compared with a reactor metres across, which is why strong fields confine well.

**Example 6: confinement time needed.** If ITER-like conditions give n = 1.0 × 10²⁰ m⁻³ and T = 15 keV, what confinement time meets n T τ_E = 3 × 10²¹ keV s/m³?

1. τ_E = 3 × 10²¹ / (1.0 × 10²⁰ × 15) = 2.0 s.
2. That is a long time for a 150-million-degree plasma to hold its heat, and it is why fusion devices must be large: confinement time grows with size.

## Common mistakes

- Thinking a plasma is just a hot gas. The defining feature is collective behaviour driven by long-range electromagnetic forces.
- Saying NIF produced net energy. It produced more fusion energy than the laser light delivered to the target, but far less than the electricity the facility used.
- Mixing up Q (plasma gain) with engineering gain (electricity out versus electricity in).
- Thinking a magnetic field stops particles completely. It confines motion across field lines; particles still stream along them and drift slowly across.
- Assuming a fusion plasma could run away like a fission chain reaction. It holds very little fuel and stops quickly if conditions are lost (tritium and neutron activation still need careful safety design).

## Key terms

- **Plasma**: an ionised gas showing collective behaviour.
- **Debye length**: the distance over which a plasma screens out an electric charge, √(ε₀kT_e/(ne²)).
- **Plasma frequency**: the natural oscillation frequency of electrons in a plasma; waves below it are reflected.
- **Larmor radius**: the radius of a charged particle's spiral around a magnetic field line.
- **Tokamak**: a toroidal magnetic confinement device using a large plasma current to twist the field.
- **Stellarator**: a toroidal device whose twisted field comes entirely from shaped external coils.
- **Inertial confinement fusion**: compressing and heating a fuel pellet so fast that it fuses before flying apart.
- **Lawson criterion / triple product**: the n T τ_E threshold for a self-sustaining fusion plasma.
- **Ignition**: the condition in which fusion self-heating sustains or exceeds the energy losses (for NIF, fusion yield exceeding laser energy on target).
- **Magnetic reconnection**: the sudden rearrangement of magnetic field lines that releases stored energy, as in solar flares.

## Check yourself

1. What happens to the Debye length if the density is increased 100 times at the same temperature?
Answer: λ_D ∝ 1/√n, so it becomes 10 times smaller.

2. Why can short-wave radio travel round the Earth but satellite TV signals cannot be reflected by the ionosphere?
Answer: Frequencies below the ionosphere's plasma frequency (several MHz) are reflected; satellite frequencies (GHz) are far above it and pass through.

3. Why does a tokamak need a twisted field rather than a simple ring-shaped one?
Answer: In a purely toroidal field, curvature drifts separate electrons and ions, creating an electric field that pushes the plasma outwards; twisting the field lines averages the drifts away.

4. What is the main practical advantage of a stellarator over a tokamak, and its main drawback?
Answer: It needs no large plasma current, so it can run continuously without current disruptions; its coils are complex three-dimensional shapes that are hard to design and build.

5. In D–T fusion, why does the neutron carry most of the energy?
Answer: The two products share equal and opposite momentum, so the lighter particle (the neutron) gets the larger share of kinetic energy, about 80 %.

6. State what NIF achieved on 5 December 2022 and one reason it is not yet a power source.
Answer: It released 3.15 MJ of fusion energy from 2.05 MJ of laser energy on target, the first laboratory ignition; but the lasers drew about 300 MJ from the grid, and the facility fires only a few shots a day.

## Sources and further reading
- [NASA media and information](https://www.nasa.gov): NASA's Sun facts page, solar wind and space weather pages, and the Parker Solar Probe mission pages.
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the chapters on electric and magnetic forces on charges and on nuclear physics.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 2, chapter 11 on magnetic forces and fields (including helical motion), and Volume 3, chapter 10 on nuclear fusion.
- [MIT OpenCourseWare](https://ocw.mit.edu): introductory plasma physics and fusion energy courses from the Department of Nuclear Science and Engineering.
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): ε₀, e, the electron and proton masses and the atomic mass unit used in the examples.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Plasma (physics)", "Debye length", "Tokamak", "Stellarator" and "Lawson criterion".
