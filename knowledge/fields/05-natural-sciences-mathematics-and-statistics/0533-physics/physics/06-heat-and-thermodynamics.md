---
title: Heat and Thermodynamics
subject: 0533/physics
order: 6
levels: [3, 6]
sources: [light-and-matter]
further_reading: [openstax-university-physics, feynman-lectures, nist-codata, mit-ocw]
---
# Heat and Thermodynamics

Thermodynamics is the physics of heat, temperature and energy conversion. It explains why a metal spoon feels colder than a wooden one, how much energy it takes to boil a kettle, why gases push harder when heated, and why no engine can turn all of its fuel's energy into useful work. This lesson connects the everyday, large-scale picture (temperature, pressure, heat) with the microscopic picture of countless jiggling molecules, and ends with the four laws of thermodynamics and the concept of entropy, which gives time its direction.

## Temperature and the kinetic picture

All matter is made of particles in constant random motion. **Temperature** is a measure of the average kinetic energy of that random motion. Hotter means faster-moving particles on average.

Three temperature scales are common:

- **Celsius** (°C): water freezes at 0 °C and boils at about 100 °C at standard atmospheric pressure.
- **Kelvin** (K): the SI scale. It starts at **absolute zero**, the lowest possible temperature, where random thermal motion is at its minimum. T(K) = T(°C) + 273.15, so absolute zero is −273.15 °C. A change of 1 K equals a change of 1 °C. Since 2019 the kelvin has been defined by fixing the Boltzmann constant at exactly k = 1.380 649 × 10⁻²³ J/K.
- **Fahrenheit** (°F), used in the United States: T(°F) = 1.8 × T(°C) + 32.

For an ideal gas, kinetic theory gives a direct link between temperature and molecular motion: the average translational kinetic energy of one molecule is

`KE_avg = (3/2) k T`

At room temperature (300 K) this is about 6.2 × 10⁻²¹ J per molecule. Nitrogen molecules in the air around you are moving at typical speeds of around 500 m/s.

Two objects are in **thermal equilibrium** when no net energy flows between them; they are then at the same temperature. The **zeroth law of thermodynamics** says that if A and B are each in equilibrium with C, then A and B are in equilibrium with each other. It sounds obvious, but it is what makes thermometers meaningful.

## Heat, internal energy and specific heat capacity

**Internal energy** is the total kinetic and potential energy of all the particles in an object. **Heat** is energy *transferred* because of a temperature difference, always flowing spontaneously from hotter to colder. An object does not "contain heat"; it contains internal energy, and heat is energy on the move.

The energy needed to change an object's temperature depends on its mass, the material and the temperature change:

`Q = m c ΔT`

where c is the **specific heat capacity**, the energy needed to raise 1 kg by 1 K. Water's value is unusually high, about 4180 J/(kg K) at room temperature, compared with about 900 J/(kg K) for aluminium and about 385 J/(kg K) for copper. That is why the sea warms and cools slowly, keeping coastal climates mild, and why water is so good for cooling engines and storing heat in heating systems.

When hot and cold objects are mixed in an insulated container, energy lost by the hot one equals energy gained by the cold one. This **method of mixtures** is the basis of calorimetry.

Heat moves in three ways:

- **Conduction**: energy passed from particle to particle through a material. Metals conduct well because free electrons carry energy quickly; that is why metal feels colder to the touch than wood at the same temperature: it draws energy from your hand faster.
- **Convection**: bulk movement of a fluid, as warm, less dense fluid rises and cooler fluid sinks.
- **Radiation**: emission of electromagnetic waves, mostly infrared at everyday temperatures. It needs no medium, which is how the Sun's energy reaches Earth. The power radiated by a perfect emitter is P = σ A T⁴ (the Stefan–Boltzmann law), with σ ≈ 5.67 × 10⁻⁸ W m⁻² K⁻⁴.

## Changes of phase

Adding energy to ice at 0 °C does not warm it; it melts it. During a **phase change** the temperature stays constant while energy goes into breaking the bonds that hold particles in place (melting) or free them entirely (boiling). The energy per kilogram is the **specific latent heat**:

`Q = m L`

For water, the latent heat of fusion (melting) is about 334 kJ/kg and the latent heat of vaporisation (boiling) at 100 °C is about 2260 kJ/kg, nearly seven times larger. This large value is why steam burns are so severe: steam releases its latent heat as it condenses on skin. It is also why sweating cools you: evaporating water takes its latent heat from your body.

| Process | Energy | Example |
|---|---|---|
| melting / freezing | taken in / given out | ice cube in a drink |
| boiling or evaporation / condensation | taken in / given out | sweating; dew forming |
| sublimation | taken in | dry ice (solid CO₂) turning straight to gas |

The boiling point depends on pressure. At high altitude, where air pressure is lower, water boils below 100 °C; in a pressure cooker it boils above it.

## The gas laws and the ideal gas

Gases are the simplest state of matter to describe, because their particles are far apart and interact only in brief collisions. **Pressure** is force per unit area, p = F/A, measured in pascals (1 Pa = 1 N/m²). Gas pressure comes from countless molecules hitting the container walls. Standard atmospheric pressure is defined as 101 325 Pa.

Three classic laws describe a fixed amount of gas (with temperatures always in kelvin):

- **Boyle's law** (constant temperature): p V = constant. Squeeze a gas to half its volume and its pressure doubles.
- **Charles's law** (constant pressure): V / T = constant. Heat a gas and it expands.
- **Pressure law** (constant volume): p / T = constant. This is why aerosol cans warn against heating.

They combine into the **ideal gas law**:

`p V = n R T` or equivalently `p V = N k T`

where n is the number of moles, N the number of molecules, and R = N_A k ≈ 8.314 J/(mol K) is the molar gas constant. Because both N_A and k are exact in the SI, R is exact too. Real gases follow this law well at low pressure and high temperature, and deviate when the molecules are crowded or slow enough for their attractions to matter.

## The first law: energy conservation

The **first law of thermodynamics** is conservation of energy applied to heat and work. For a system,

`ΔU = Q − W`

where ΔU is the change in internal energy, Q is the heat added to the system and W is the work done *by* the system (for example by a gas pushing out a piston). Some books write ΔU = Q + W with W the work done *on* the system; the physics is the same, so always check which sign convention is being used.

The first law rules out a **perpetual motion machine of the first kind**, one that produces work from nothing. Energy can only be converted, never created.

Compressing a gas quickly (so there is no time for heat to escape) raises its temperature, because the work done on it increases its internal energy. That is why a bicycle pump gets warm and how a diesel engine ignites fuel without a spark. Letting a gas expand quickly cools it, which is the principle behind refrigerators and the cold feel of a spray can in use.

## The second law, engines and entropy

Energy is conserved, but not all energy is equally useful. The **second law of thermodynamics** can be stated in two equivalent ways:

- Heat does not flow spontaneously from a colder body to a hotter one (Clausius statement).
- No engine operating in a cycle can turn heat from a single hot source entirely into work (Kelvin–Planck statement).

A **heat engine** takes in heat Q_h from a hot source, does work W, and rejects heat Q_c to a cold sink. By the first law W = Q_h − Q_c. Its **efficiency** is

`η = W / Q_h = 1 − Q_c / Q_h`

In 1824 Sadi Carnot showed that the most efficient possible engine working between two temperatures (in kelvin) has efficiency

`η_max = 1 − T_c / T_h`

No real engine reaches it, because of friction and heat leaks, but it sets the target. To improve efficiency, make the hot side hotter or the cold side colder. Power stations and car engines typically convert well under half of their fuel energy into work, mainly because of this limit.

A **refrigerator** or **heat pump** is a heat engine run backward: it uses work to move heat from cold to hot. The second law allows this, because work is put in. A heat pump can deliver several joules of heat to a house for each joule of electrical work, since most of the heat is drawn from outside.

**Entropy** (S) makes the second law quantitative. When heat Q is transferred reversibly at temperature T, the entropy change is ΔS = Q/T, in J/K. The second law then says that the total entropy of an isolated system never decreases. Ludwig Boltzmann gave entropy a microscopic meaning: S = k ln W, where W is the number of microscopic arrangements consistent with the large-scale state. Disordered states vastly outnumber ordered ones, so systems drift toward disorder simply because it is overwhelmingly more probable. Spilled ink spreads through water; it never gathers itself back into a drop. This one-way drift is often called the **arrow of time**.

The **third law** completes the set: as temperature approaches absolute zero, the entropy of a perfect crystal approaches a minimum, and absolute zero cannot be reached in a finite number of steps.

## Worked examples

**Example 1: boiling a kettle.** How much energy is needed to heat 1.5 kg of water from 20 °C to 100 °C, and how long does a 2.0 kW kettle take if all its energy goes into the water? Use c = 4180 J/(kg K).

1. ΔT = 100 − 20 = 80 K.
2. Q = m c ΔT = 1.5 × 4180 × 80 = 501 600 J ≈ 502 kJ.
3. Time = energy / power = 501 600 / 2000 = 251 s, about 4.2 minutes.
4. Real kettles take a little longer because some energy heats the kettle and the air.

**Example 2: mixing water.** 0.20 kg of water at 80 °C is mixed with 0.30 kg at 20 °C in an insulated cup. What is the final temperature?

1. Heat lost by hot water = heat gained by cold water: 0.20 × c × (80 − T) = 0.30 × c × (T − 20).
2. c cancels: 16 − 0.20 T = 0.30 T − 6.
3. 22 = 0.50 T, so T = 44 °C.

**Example 3: melting ice and its entropy.** How much energy melts 0.50 kg of ice at 0 °C? What is the entropy change of 1.0 kg of ice melting?

1. Q = m L = 0.50 × 334 kJ/kg = 167 kJ.
2. For 1.0 kg: Q = 334 000 J, absorbed at T = 273.15 K.
3. ΔS = Q / T = 334 000 / 273.15 = 1223 J/K, about 1.22 kJ/K. The liquid is more disordered than the crystal, so entropy rises.

**Example 4: the molar volume of a gas.** What volume does 1.00 mol of an ideal gas occupy at 0 °C and 101 325 Pa?

1. T = 273.15 K; R = 8.314 J/(mol K).
2. V = n R T / p = 1.00 × 8.314 × 273.15 / 101 325 = 0.022 41 m³.
3. That is 22.4 litres, the familiar molar volume at these conditions.

**Example 5: the Carnot limit.** An engine runs between a hot source at 500 K and the surroundings at 300 K. What is the maximum possible efficiency? If a real engine takes in 1000 J and does 300 J of work, what is its efficiency?

1. η_max = 1 − 300/500 = 0.40, or 40 %.
2. Real engine: η = 300 / 1000 = 30 %. It rejects 1000 − 300 = 700 J to the cold side.
3. The real engine reaches three-quarters of the theoretical maximum.

**Example 6: heat flow raises total entropy.** 1000 J of heat flows from a large body at 400 K to another at 300 K. What is the total entropy change?

1. Hot body loses entropy: −1000/400 = −2.50 J/K.
2. Cold body gains entropy: +1000/300 = +3.33 J/K.
3. Total: +0.83 J/K. It is positive, as the second law requires; the reverse flow would give a negative total, which is why it never happens by itself.

## Common mistakes

- Treating heat and temperature as the same. A bath at 40 °C holds far more internal energy than a spark at 1000 °C.
- Saying an object "contains heat". It contains internal energy; heat is energy in transfer.
- Using Celsius in the gas laws or the Carnot formula. Always use kelvin.
- Expecting the temperature to rise during melting or boiling.
- Thinking cold "flows" into things. Energy flows from hot to cold.
- Believing better engineering could reach 100 % heat-engine efficiency. The second law forbids it.
- Mixing up sign conventions for work in the first law.

## Key terms

- **Temperature**: a measure of the average kinetic energy of particles' random motion.
- **Absolute zero**: 0 K, or −273.15 °C, the lowest possible temperature.
- **Internal energy**: the total kinetic and potential energy of a system's particles.
- **Heat**: energy transferred because of a temperature difference.
- **Specific heat capacity**: energy needed to raise the temperature of 1 kg of a substance by 1 K.
- **Specific latent heat**: energy needed to change the phase of 1 kg of a substance without changing its temperature.
- **Ideal gas law**: p V = n R T.
- **Boltzmann constant**: k = 1.380 649 × 10⁻²³ J/K, exact, linking temperature to energy.
- **First law of thermodynamics**: ΔU = Q − W; energy is conserved.
- **Second law of thermodynamics**: the entropy of an isolated system never decreases; heat flows spontaneously only from hot to cold.
- **Heat engine**: a device that turns part of the heat flowing from hot to cold into work.
- **Carnot efficiency**: the maximum efficiency, 1 − T_c/T_h, for an engine between two temperatures.
- **Entropy**: a measure of the number of microscopic arrangements of a system; loosely, its disorder.

## Check yourself

1. Convert 25 °C and −40 °C to kelvin.
Answer: 298.15 K and 233.15 K.

2. How much energy is needed to heat 2.0 kg of aluminium (c ≈ 900 J/(kg K)) by 15 K?
Answer: Q = 2.0 × 900 × 15 = 27 000 J = 27 kJ.

3. How much energy does it take to boil away 0.10 kg of water already at 100 °C?
Answer: Q = m L = 0.10 × 2260 kJ/kg = 226 kJ.

4. A gas at 300 kPa (absolute) and 283 K is heated at constant volume to 313 K. What is its new pressure?
Answer: p₂ = 300 × 313 / 283 ≈ 332 kPa.

5. A gas occupies 3.0 L at 100 kPa. At constant temperature it is squeezed to 1.2 L. What is the new pressure?
Answer: By Boyle's law, p₂ = 100 × 3.0 / 1.2 = 250 kPa.

6. A gas absorbs 500 J of heat and does 200 J of work on its surroundings. What is the change in its internal energy?
Answer: ΔU = Q − W = 500 − 200 = 300 J.

7. What is the Carnot efficiency of an engine running between 600 K and 300 K?
Answer: 1 − 300/600 = 0.50, or 50 %.

8. Why does a heat pump not break the second law even though it moves heat from cold outside air into a warm house?
Answer: It uses work (electrical energy) to do so; the second law only forbids heat flowing from cold to hot *by itself*, and total entropy still increases.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the chapters on thermodynamics in the conservation-laws volume, including entropy and the kinetic theory of gases.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 2, chapters 1 to 4, on temperature and heat, the kinetic theory of gases, the first law and the second law with entropy.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume I, chapters 39 to 46, on kinetic theory, statistical mechanics, the laws of thermodynamics and ratchets (read online; link only).
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): exact values of k and N_A, and the derived molar gas constant and Stefan–Boltzmann constant.
- [MIT OpenCourseWare](https://ocw.mit.edu): course 8.044, Statistical Physics I, for the next step after this lesson.
