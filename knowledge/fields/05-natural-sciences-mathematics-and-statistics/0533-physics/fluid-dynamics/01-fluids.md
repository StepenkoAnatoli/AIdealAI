---
title: Fluids
subject: 0533/fluid-dynamics
order: 1
levels: [3, 6]
sources: [nasa, wikipedia-en]
further_reading: [openstax-university-physics, mit-ocw, feynman-lectures]
---
# Fluids

A fluid is anything that flows: liquids such as water and blood, and gases such as air. This lesson starts with fluids at rest (pressure, how it grows with depth, and buoyancy), then moves to fluids in motion: the continuity equation, Bernoulli's principle, viscosity, the Reynolds number that separates smooth from turbulent flow, and finally how a wing produces lift, a topic where a popular explanation is wrong.

## Pressure and density

The **density** of a substance is its mass per unit volume, ρ = m/V, in kg/m³. Fresh water is about 1000 kg/m³, sea water about 1025 kg/m³, ice about 917 kg/m³ and air at sea level about 1.2 kg/m³. Liquids are nearly incompressible; gases are easily squeezed, so their density changes with pressure and temperature.

**Pressure** is force per unit area, p = F/A, measured in pascals (1 Pa = 1 N/m²). A fluid at rest pushes equally in all directions at any point, and always at right angles to any surface it touches. That is why a sharp knife (small area) cuts and snowshoes (large area) stop you sinking: the same force over a different area gives a different pressure.

The air above us presses down with **atmospheric pressure**, which at sea level averages about 101 kPa; the "standard atmosphere" is defined as exactly 101 325 Pa. We do not notice it because fluids inside our bodies push back equally. Pressure gauges usually read **gauge pressure**, the pressure above atmospheric; **absolute pressure** = gauge pressure + atmospheric pressure. A tyre gauge reading 220 kPa means about 320 kPa absolute.

## Pressure with depth and Pascal's principle

Consider a column of fluid of height h and cross-sectional area A. Its weight, ρAhg, must be supported by the extra pressure at the bottom. Dividing by A:

`p = p₀ + ρ g h`

where p₀ is the pressure at the top surface. Pressure in a liquid at rest depends only on depth, not on the shape or width of the container: a narrow tube and a wide lake have the same pressure at the same depth. In water, the pressure rises by about one atmosphere for every 10 m of depth, which is why divers must equalise their ears and surface slowly.

The same idea explains the **barometer**. A column of liquid in a sealed tube, with vacuum at the top, is held up by atmospheric pressure. For mercury (density about 13 500 kg/m³) the column is about 760 mm tall; for water it would be over 10 m. This is also why a suction pump cannot lift water more than about 10 m: the atmosphere can push it no higher.

**Pascal's principle**: a pressure change applied to an enclosed fluid is passed undiminished to every part of the fluid. A **hydraulic press** or car brake uses this. A small force on a small piston creates a pressure that acts on a large piston, producing a large force: F₂ = F₁ × (A₂/A₁). Energy is still conserved: the large piston moves a much shorter distance than the small one, so the work done is the same.

## Buoyancy and Archimedes' principle

Pressure increases with depth, so a submerged object is pushed up harder on its bottom than down on its top. The net upward force is the **buoyant force**, and **Archimedes' principle** gives its size:

**The buoyant force on an object equals the weight of fluid it displaces.**

`F_b = ρ_fluid × V_displaced × g`

Three cases follow:

- If the object's average density is greater than the fluid's, its weight exceeds the maximum buoyant force and it sinks. A steel bolt sinks in water.
- If it is less dense, it floats, sinking just far enough to displace its own weight of fluid. The fraction submerged equals ρ_object/ρ_fluid.
- If the densities are equal, it stays wherever it is put. Fish and submarines adjust their average density (with swim bladders or ballast tanks) to do this.

A steel ship floats because its hull encloses a large volume of air, making its average density less than water's. A hot-air balloon rises because its hot air is less dense than the cooler air it displaces.

## Fluids in motion: continuity

Moving fluids are complicated, so we start with an idealised fluid: **incompressible** (constant density), **non-viscous** (no internal friction), and in **steady flow** (the velocity at each point does not change with time). The paths followed by small parcels of fluid are **streamlines**; in steady flow they never cross.

The **volume flow rate** Q is the volume passing a point per second: Q = A v, where A is the cross-sectional area and v the average speed, in m³/s. Because an incompressible fluid cannot pile up or vanish, the flow rate must be the same everywhere along a pipe:

`A₁ v₁ = A₂ v₂` (the **continuity equation**)

Where a pipe narrows, the fluid speeds up: put your thumb over a garden hose and the water squirts faster. Blood flows slowly in the capillaries because their total cross-sectional area is far larger than that of the aorta.

## Bernoulli's principle

As fluid speeds up into a narrow section, something must push it forward: the pressure behind it must be higher than the pressure ahead. Applying conservation of energy to a small parcel moving along a streamline, with the work done by pressure included, gives **Bernoulli's equation** (published by Daniel Bernoulli in 1738):

`p + ½ρv² + ρgh = constant` along a streamline

Each term is an energy per unit volume: pressure energy, kinetic energy and gravitational potential energy. The key consequence is that **where the flow is faster, the pressure is lower**, for flow at the same height. The equation strictly holds only for steady, incompressible, non-viscous flow along a streamline, but it is a good approximation in many real cases, including air at speeds well below the speed of sound.

Applications:

- **Venturi meter**: a pipe with a narrow throat. The pressure drop at the throat, measured by gauges, reveals the flow speed. Carburettors and some medical nebulisers use the low pressure at a throat to draw in a second fluid.
- **Pitot tube**: a tube facing into the flow, where air comes to rest and its pressure rises by ½ρv². Comparing this with the static pressure gives an aircraft its airspeed.
- **Torricelli's law**: water leaving a hole a depth h below the surface of an open tank emerges at v = √(2gh), the same speed as an object falling through h.

Bernoulli's equation is often over-applied. Popular demonstrations, such as blowing over a strip of paper, also involve other effects, such as air following a curved surface. Use the equation within its assumptions.

## Viscosity and the Reynolds number

Real fluids resist flowing. **Viscosity** is a fluid's internal friction: adjacent layers moving at different speeds drag on each other. Honey is far more viscous than water, which is about 50 times more viscous than air. For many fluids (Newtonian fluids), the drag force per unit area between layers is proportional to the rate at which the speed changes across them:

`shear stress = μ × (dv/dy)`

where μ is the (dynamic) **viscosity**, in pascal seconds. At 20 °C, water has μ ≈ 1.0 × 10⁻³ Pa·s and air about 1.8 × 10⁻⁵ Pa·s. Viscosity of liquids falls steeply as they warm (think of warm syrup), while that of gases rises slightly.

Because of viscosity, fluid touching a wall does not slip: it is at rest relative to the wall (the **no-slip condition**). In smooth flow through a round pipe, speed is zero at the wall and greatest at the centre. **Poiseuille's law** gives the flow rate:

`Q = π r⁴ Δp / (8 μ L)`

for a pipe of radius r and length L with pressure difference Δp. The r⁴ is striking: halving a pipe's radius cuts the flow to one sixteenth at the same pressure. That is why a small narrowing of an artery can greatly reduce blood flow.

A small sphere of radius r moving slowly at speed v through a viscous fluid feels a drag force F = 6πμrv (**Stokes's law**), valid when the flow around it is smooth. It explains why fine mist droplets and dust fall so slowly.

Flow is either **laminar**, in smooth layers, or **turbulent**, with chaotic eddies and swirls. Which one occurs depends on the dimensionless **Reynolds number**:

`Re = ρ v L / μ`

where L is a typical size, such as a pipe's diameter. Re compares the fluid's tendency to keep moving (inertia) with viscosity's tendency to smooth things out. Osborne Reynolds studied this with dye in glass pipes in the 1880s. For flow in a straight pipe, Re below about 2000 to 2300 gives laminar flow, and above a few thousand the flow is usually turbulent, with a transition range in between. Turbulence greatly increases drag and mixing. Because the Reynolds number has no units, a scale model tested at the same Re behaves like the full-size object, which is the basis of wind-tunnel testing.

## How a wing makes lift

A wing moving through air produces an upward force called **lift**. The correct explanation has two halves that describe the same thing:

1. **The wing turns the air downward.** A wing meets the air at a slight upward tilt (the **angle of attack**) and is usually curved (cambered). The flow follows the wing's shape and leaves the trailing edge moving downward. Air is given downward momentum, so by Newton's third law the air pushes the wing up. The downwash behind an aircraft is real and measurable.
2. **There is a pressure difference.** The flow pattern that turns the air has lower pressure over the top of the wing and higher pressure underneath. Air over the top moves faster, which is consistent with Bernoulli's equation along each streamline. The total pressure difference across the wing area is the lift.

Neither half is "the real reason" with the other wrong; they are two accounts of the same flow, linked by Newton's laws. A full calculation needs the equations of fluid flow, together with the condition that air leaves a sharp trailing edge smoothly.

A popular explanation is wrong. It says that air going over the longer, curved top surface must "catch up" with air going underneath, arriving at the trailing edge at the same time, so it must go faster. There is no such rule. In wind tunnels the air over the top actually reaches the trailing edge well **before** the air underneath, and the speed difference is much larger than the equal-transit-time idea predicts. The explanation also cannot account for flat or symmetric wings producing lift, or aircraft flying upside down, both of which work by setting a suitable angle of attack.

Engineers summarise lift with the **lift equation**:

`L = ½ ρ v² S C_L`

where S is the wing area and C_L the **lift coefficient**, which depends on the wing's shape and angle of attack. Lift grows with the square of airspeed. Raising the angle of attack increases C_L, but only up to a critical angle (often around 15° for ordinary wings), beyond which the flow separates from the upper surface, lift falls sharply, and the wing **stalls**.

## Worked examples

**Example 1: pressure under water.** What is the pressure 10 m below the surface of a freshwater lake? Use g = 9.81 m/s² and p₀ = 101 325 Pa.

1. Extra pressure from the water: ρgh = 1000 × 9.81 × 10 = 98 100 Pa, about 98 kPa.
2. Absolute pressure: 101 325 + 98 100 = 199 425 Pa, about 199 kPa, roughly twice atmospheric pressure.

**Example 2: an iceberg.** What fraction of an iceberg lies below the surface of the sea?

1. Floating, fraction submerged = ρ_ice/ρ_sea = 917/1025 = 0.895.
2. About 89% is hidden below the waterline, and only about a tenth shows.

**Example 3: a hydraulic lift.** A small piston of diameter 2.0 cm pushes on a large piston of diameter 20 cm. What force on the small piston lifts a 50 000 N load?

1. Area ratio = (20/2.0)² = 100.
2. F₁ = 50 000 / 100 = 500 N. To raise the load 1 cm, the small piston must move 100 cm.

**Example 4: continuity and Bernoulli.** Water flows at 2.0 m/s through a horizontal pipe of diameter 4.0 cm, which narrows to 2.0 cm.

1. Area falls by (4.0/2.0)² = 4, so v₂ = 4 × 2.0 = 8.0 m/s.
2. Bernoulli at the same height: p₁ − p₂ = ½ρ(v₂² − v₁²) = 0.5 × 1000 × (64 − 4) = 30 000 Pa = 30 kPa.
3. Flow rate: Q = A₁v₁ = π × 0.020² × 2.0 = 2.5 × 10⁻³ m³/s, about 2.5 litres per second.

**Example 5: Torricelli.** How fast does water leave a hole 5.0 m below the surface of an open tank?

1. v = √(2gh) = √(2 × 9.81 × 5.0) = √98.1 = 9.9 m/s.

**Example 6: laminar or turbulent?** Water (μ = 1.0 × 10⁻³ Pa·s) flows at 1.0 m/s in a pipe 2.0 cm across.

1. Re = ρvD/μ = 1000 × 1.0 × 0.020 / 1.0 × 10⁻³ = 20 000.
2. This is far above about 2300, so the flow is turbulent. Household plumbing is usually turbulent.

**Example 7: lift on a light aircraft.** A wing of area 16 m² flies at 50 m/s in sea-level air (ρ = 1.225 kg/m³) with C_L = 0.50.

1. L = ½ × 1.225 × 50² × 16 × 0.50 = 12 250 N.
2. That supports a mass of 12 250 / 9.81 ≈ 1250 kg in level flight. At half the speed, lift falls to a quarter, which is why aircraft need higher angles of attack, or flaps, to fly slowly.

## Common mistakes

- Thinking pressure at a depth depends on the amount of water above. It depends only on depth and density.
- Forgetting to add atmospheric pressure when absolute pressure is needed.
- Believing heavy objects sink and light ones float. What matters is average density compared with the fluid's.
- Using Bernoulli's equation across different streamlines, in strongly viscous flow, or for fast, compressible gas flow without care.
- Thinking faster flow means higher pressure. For the same height, faster flow along a streamline has lower pressure.
- Assuming flow rate scales with pipe area under a fixed pressure difference. In laminar flow it scales with radius to the fourth power.
- Explaining lift by "equal transit time". Air over the top does not have to meet the air underneath at the trailing edge, and in fact arrives earlier.

## Key terms

- **Density**: mass per unit volume.
- **Pressure**: force per unit area, in pascals.
- **Gauge pressure**: pressure above atmospheric pressure.
- **Pascal's principle**: pressure applied to an enclosed fluid is transmitted undiminished throughout it.
- **Buoyant force**: the upward force from a fluid, equal to the weight of fluid displaced (Archimedes' principle).
- **Streamline**: the path followed by a small parcel of fluid in steady flow.
- **Continuity equation**: A₁v₁ = A₂v₂ for incompressible flow.
- **Bernoulli's equation**: p + ½ρv² + ρgh is constant along a streamline in ideal flow.
- **Viscosity**: a fluid's internal friction, resisting relative motion between layers.
- **Laminar flow**: smooth flow in layers.
- **Turbulent flow**: irregular flow with eddies and strong mixing.
- **Reynolds number**: Re = ρvL/μ, the ratio of inertial to viscous effects.
- **Angle of attack**: the angle between a wing and the oncoming air.
- **Stall**: a sudden loss of lift when the flow separates from a wing at too high an angle of attack.

## Check yourself

1. A dam holds back a lake 30 m deep. Does a longer lake behind the same dam increase the water pressure at its base?
Answer: No. The pressure depends only on depth (ρgh), not on how much water lies behind.

2. A block of wood of density 600 kg/m³ floats in fresh water. What fraction is submerged?
Answer: 600/1000 = 0.60, so 60%.

3. Why can a water barometer not be built conveniently, and how tall would it be?
Answer: Atmospheric pressure supports a water column of 101 325/(1000 × 9.81) ≈ 10.3 m, which is impractically tall.

4. A pipe's diameter is halved. By what factor does the speed of an incompressible fluid change?
Answer: The area falls by 4, so the speed rises by a factor of 4.

5. A Pitot tube on a light aircraft measures a pressure rise of 1500 Pa in air of density 1.225 kg/m³. What is the airspeed?
Answer: ½ρv² = 1500, so v = √(2 × 1500/1.225) ≈ 49.5 m/s.

6. In laminar flow, an artery's radius is reduced by half with the same pressure difference. What happens to the blood flow?
Answer: By Poiseuille's law it falls to (1/2)⁴ = 1/16 of its original value.

7. A water droplet of radius 10 µm falls through air. Is Stokes's law likely to apply?
Answer: Yes. It falls at only about 1 cm/s, and its Reynolds number is far below 1, so the flow around it is smooth.

8. How can an aircraft fly upside down if lift comes from wing curvature?
Answer: Lift comes mainly from turning the airflow downward; inverted, the pilot sets an angle of attack that still deflects air downward.

## Sources and further reading
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 1, chapter 14, "Fluid Mechanics", on pressure, buoyancy, Bernoulli's equation and viscosity.
- [NASA media and information](https://www.nasa.gov): NASA Glenn Research Center's Beginner's Guide to Aeronautics, including its pages on how lift is made and on incorrect theories of lift.
- [MIT OpenCourseWare](https://ocw.mit.edu): the introductory fluid mechanics courses in mechanical engineering, with lecture notes and problem sets.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume II, chapters 40 and 41, "The Flow of Dry Water" and "The Flow of Wet Water" (read online; link only).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Bernoulli's principle", "Reynolds number" and "Lift (force)".
