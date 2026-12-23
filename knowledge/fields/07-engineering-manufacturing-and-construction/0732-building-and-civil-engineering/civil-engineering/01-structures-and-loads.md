---
title: Structures and Loads
subject: 0732/civil-engineering
order: 1
levels: [3, 6]
sources: [otl-essential-mechanics, wikipedia-en]
further_reading: [otl-engineering-statics, mit-ocw, icc-codes]
---
# Structures and Loads

Every bridge, building and tower must do one thing before anything else: stay up. Structural engineering is the science of making sure it does, safely and economically. This lesson introduces the main ideas: the loads that act on structures, how forces balance, how beams, columns and trusses carry load, what stress and strain mean, and why engineers build in safety factors. It ends with a fully worked simply supported beam. The methods here are the same ones taught in first-year university statics and strength of materials courses. Real designs must follow the structural code in force where the structure is built and be checked by a qualified engineer; the numbers here are teaching examples.

## Loads: what a structure must carry

A **load** is any force or effect a structure must resist. Engineers group loads by their source:

- **Dead loads (permanent actions)**: the weight of the structure itself and everything permanently attached, such as floors, walls, roof coverings and fixed equipment. They can be calculated fairly accurately from sizes and densities.
- **Live loads (imposed or variable actions)**: loads that come and go, such as people, furniture, stored goods and vehicles. Codes give minimum design values for each kind of use; a library stack room is designed for more than a bedroom.
- **Environmental loads**: **wind**, **snow**, **rain** ponding, **earthquake** (seismic) effects, temperature changes and soil or water pressure. These depend on location, so codes include maps and rules for each region.
- **Accidental loads**: impacts, explosions and fire.

Loads also differ in how they are applied. A **point load** acts at one spot (a column standing on a beam). A **distributed load** is spread along a length or over an area (a floor's weight on a beam), measured in kN/m or kN/m².

Because loads rarely all reach their maximum together, codes specify **load combinations**. Each load type is multiplied by a **load factor** and the factored loads are added. For example, one widely used European approach factors permanent loads by 1.35 and a single variable load by 1.5, while a common US approach uses 1.2 times dead load plus 1.6 times live load for one key combination. Each code has many combinations and conditions, so these are only illustrations.

## Forces and equilibrium

A **force** has a size (magnitude) and a direction, so it is a **vector**. Forces are measured in newtons (N); engineers often use kilonewtons (kN, 1,000 N). A mass of about 100 kg weighs roughly 1 kN on Earth (100 × 9.81 = 981 N).

A **moment** is the turning effect of a force about a point: moment = force × perpendicular distance, measured in kN·m. A spanner turning a nut applies a moment.

A structure that is not moving is in **static equilibrium**. In two dimensions, that means three conditions hold:

- Sum of horizontal forces = 0
- Sum of vertical forces = 0
- Sum of moments about any point = 0

These three equations are the basis of **statics**. With them we can find **support reactions**, the forces the supports push back with. A **free-body diagram**, a sketch of one part of a structure with every force acting on it, is the essential first step in every problem.

Supports are idealised: a **pin** stops movement in any direction but allows rotation; a **roller** stops movement in one direction only; a **fixed** support stops movement and rotation.

## Stress, strain and materials

Forces inside a member are spread over its cross-section. **Stress** is the internal force per unit area:

`stress σ = F / A`

measured in pascals; engineers commonly use megapascals (1 MPa = 1 N/mm²). **Tensile** stress pulls the material apart; **compressive** stress squeezes it; **shear** stress slides one part over another.

**Strain** is the change in length divided by the original length:

`strain ε = ΔL / L`

Strain has no units. For many materials, at small loads, stress is proportional to strain. This is **Hooke's law**, after Robert Hooke, who published it in 1678. The constant of proportionality is **Young's modulus**, E:

`E = σ / ε`

E measures **stiffness**. Typical values (they vary with grade and, for timber, with species and grain direction):

| Material | Approximate E |
|---|---|
| Structural steel | about 200 GPa |
| Aluminium alloys | about 70 GPa |
| Concrete | roughly 25 to 40 GPa |
| Timber (along the grain) | roughly 7 to 15 GPa |

Stiffness is not strength. **Strength** is the stress at which a material yields (deforms permanently) or breaks. Steel has a clear **yield point**; beyond it, it stretches a lot before breaking, which is called **ductility** and gives warning before collapse. Concrete and glass are **brittle**: they crack with little warning, and concrete is much weaker in tension than in compression.

## Beams and bending

A **beam** carries loads across a gap, mainly by **bending**. When a simple beam sags, its top fibres are squeezed (compression) and its bottom fibres are stretched (tension). Somewhere in between is the **neutral axis**, where there is no bending stress.

At any section along a beam there is:

- a **shear force** V, the sum of vertical forces on one side of the section;
- a **bending moment** M, the sum of moments on one side of the section.

**Shear force and bending moment diagrams** show how these vary along the beam. For a **simply supported** beam (pin at one end, roller at the other) carrying a uniform load w over span L:

- Each reaction = wL/2
- Maximum shear = wL/2, at the supports
- Maximum bending moment = wL²/8, at midspan
- Maximum deflection = 5wL⁴ / (384EI), at midspan

For a single point load P at midspan: maximum moment = PL/4, and deflection = PL³ / (48EI).

Bending stress is found from the **flexure formula**:

`σ = M y / I`

where y is the distance from the neutral axis and I is the **second moment of area**, a property of the cross-section's shape. For a rectangle of width b and depth h:

`I = b h³ / 12`

The maximum stress occurs at the top and bottom faces (y = h/2), so σ_max = M / Z, where the **section modulus** Z = I / (h/2) = b h² / 6.

Because depth is cubed in I and squared in Z, **depth is far more effective than width**. Doubling the depth of a rectangular beam makes it 8 times stiffer and 4 times stronger in bending; doubling the width only doubles both. This is why joists are placed on edge and why steel beams use an I-shape, which puts most material far from the neutral axis.

## Columns and buckling

A **column** carries load mainly in compression. A short, stocky column fails by crushing when the stress reaches the material's strength. A long, slender column fails at a much lower load by **buckling**: it suddenly bows sideways.

For an ideal slender column pinned at both ends, Leonhard Euler's formula gives the critical buckling load:

`P_cr = π² E I / L²`

Key consequences:

- Buckling load falls with the **square** of length: double the length and the buckling load drops to a quarter.
- It depends on stiffness E and on I, so hollow tubes and wide sections resist buckling well.
- The end conditions matter. A column fixed at both ends is much stronger than a pinned one; a column fixed at the base but free at the top is much weaker. Codes handle this with an **effective length** factor.

Real columns have small imperfections and off-centre loads, so design codes use reduced curves rather than the ideal Euler load.

## Trusses

A **truss** is a framework of straight members joined at their ends to form **triangles**. Triangles are rigid: unlike a rectangle, they cannot change shape unless a member changes length. In an ideal truss, members are pinned at the joints and loads are applied only at joints, so each member is either in pure **tension** or pure **compression**. This makes trusses very efficient, using little material for long spans: roof trusses, bridge trusses and transmission towers all use the idea.

Two classic analysis methods:

- **Method of joints**: apply the equilibrium equations (sum of horizontal and vertical forces = 0) at each joint in turn, starting where only two forces are unknown.
- **Method of sections**: cut through the truss and apply all three equilibrium equations to one part, which is handy for finding a member in the middle.

## Safety factors and design

No calculation is perfect. Loads may exceed predictions, materials vary, construction is never exact, and our models simplify reality. Engineers therefore design with a margin.

The traditional idea is the **factor of safety**: the ratio of the load or stress that causes failure to the load or stress actually expected:

`factor of safety = failure strength / working stress`

Modern codes often use **limit state design** (also called load and resistance factor design). Loads are increased by load factors, as described earlier, and material strengths are reduced by material or resistance factors. The structure must satisfy:

- **Ultimate limit states**: it must not collapse, break, buckle or overturn under factored loads.
- **Serviceability limit states**: under normal loads it must not deflect, vibrate or crack so much that it becomes unusable or alarming. Codes give deflection limits, often written as a fraction of span such as L/250 or L/360, depending on the code and situation.

## Worked examples

### Example 1: Stress and strain in a steel tie

A steel rod with cross-sectional area 100 mm² carries a tension of 20 kN. It is 2 m long. Take E = 200,000 MPa and yield strength 250 MPa.

- Stress σ = F / A = 20,000 N / 100 mm² = **200 MPa**.
- Strain ε = σ / E = 200 / 200,000 = **0.001**.
- Elongation ΔL = ε × L = 0.001 × 2,000 mm = **2 mm**.
- Factor of safety against yield = 250 / 200 = **1.25**, which would be too small for most real designs.

### Example 2: A simply supported timber beam

A timber beam spans L = 4 m between two supports. It carries a uniform load w = 2 kN/m (including its own weight). Its section is 75 mm wide and 225 mm deep. Take E = 10,000 MPa (10 GPa).

**Step 1: Reactions.** Total load = 2 × 4 = 8 kN. By symmetry, each support carries wL/2 = **4 kN**. Check: 4 + 4 = 8 kN, so vertical forces balance.

**Step 2: Maximum bending moment** at midspan = wL²/8 = 2 × 4² / 8 = **4 kN·m** = 4 × 10⁶ N·mm.

Check by statics: cut at midspan and take moments about the cut for the left half. The reaction 4 kN acts 2 m away: +8 kN·m. The load on the left half (2 × 2 = 4 kN) acts at its centre, 1 m away: -4 kN·m. Net = 4 kN·m. It matches.

**Step 3: Section properties.**
I = b h³ / 12 = 75 × 225³ / 12 ≈ 71,191,406 mm⁴ (about 7.12 × 10⁷ mm⁴).
Z = b h² / 6 = 75 × 225² / 6 = 632,812.5 mm³.

**Step 4: Maximum bending stress.** σ = M / Z = 4,000,000 / 632,812.5 ≈ **6.32 MPa**, compressive at the top face and tensile at the bottom. A designer compares this with the allowed bending strength for the timber grade in the local code.

**Step 5: Maximum shear stress.** For a rectangle, maximum shear stress = 1.5 V / A = 1.5 × 4,000 / (75 × 225) ≈ **0.36 MPa**, at the neutral axis near the supports.

**Step 6: Midspan deflection.** Use N and mm: w = 2 kN/m = 2 N/mm, L = 4,000 mm.
δ = 5 w L⁴ / (384 E I) = 5 × 2 × 4,000⁴ / (384 × 10,000 × 71,191,406) ≈ **9.36 mm**.

**Step 7: Serviceability check.** If the applicable limit were L/360, the allowed deflection would be 4,000 / 360 ≈ 11.1 mm. Since 9.36 mm < 11.1 mm, this example beam passes that check (span/deflection ≈ 427). Under a stricter limit it might not.

### Example 3: A simple triangular truss

A symmetrical triangular truss spans 6 m with its apex 2 m above the supports. A 10 kN load acts at the apex. Supports are a pin and a roller.

**Step 1: Reactions.** By symmetry each support carries **5 kN** upward.

**Step 2: Angle of the sloping members.** Each covers 3 m horizontally and 2 m vertically, so tan θ = 2/3, θ ≈ 33.7°.

**Step 3: Joint at the left support.** Forces: reaction 5 kN up, sloping member force F, horizontal tie force T.
Vertical: F sin θ = 5, so F = 5 / sin 33.7° ≈ 5 / 0.555 ≈ **9.01 kN**, acting towards the joint, so the sloping member is in **compression**.
Horizontal: T = F cos θ ≈ 9.01 × 0.832 ≈ **7.5 kN**, pulling away from the joint, so the tie is in **tension**.
Check: T = 5 / tan θ = 5 × 3 / 2 = 7.5 kN.

### Example 4: Buckling of a timber post

A 100 × 100 mm timber post, 3 m tall, pinned at both ends, with E = 10,000 MPa.

I = 100⁴ / 12 ≈ 8.33 × 10⁶ mm⁴.
P_cr = π² × 10,000 × 8.33 × 10⁶ / 3,000² ≈ **91.4 kN** (ideal Euler load).
At 6 m tall the load falls to a quarter, about **22.8 kN**. Real design would apply code reductions for imperfections and material variability.

## Common mistakes

- Forgetting the beam's own weight or other dead loads.
- Mixing units, especially kN with N and m with mm. Converting everything to N and mm (so stresses come out in MPa) avoids many errors.
- Confusing stiffness (E) with strength.
- Using the uniform-load formulas for a point load, or the reverse.
- Thinking a wider beam helps as much as a deeper one.
- Checking strength but not deflection, or the reverse.
- Treating ideal Euler buckling loads as safe design loads.
- Drawing no free-body diagram before writing equations.
- Using load factors or deflection limits from one code as if they applied everywhere.

## Key terms

- **Dead load**: the permanent weight of the structure and fixed parts.
- **Live (imposed) load**: variable loads from use and occupancy.
- **Equilibrium**: the state where all forces and moments balance.
- **Reaction**: a force supplied by a support.
- **Moment**: force times perpendicular distance; a turning effect.
- **Stress**: internal force per unit area.
- **Strain**: change in length divided by original length.
- **Young's modulus (E)**: stress divided by strain in the elastic range; a measure of stiffness.
- **Second moment of area (I)**: a section property measuring resistance to bending.
- **Section modulus (Z)**: I divided by the distance to the extreme fibre.
- **Neutral axis**: the line in a bent beam with zero bending stress.
- **Buckling**: sudden sideways failure of a slender compression member.
- **Truss**: a triangulated framework of members in tension or compression.
- **Factor of safety**: ratio of failure capacity to expected demand.
- **Limit state**: a condition beyond which a structure no longer meets a design requirement.

## Check yourself

1. Name three kinds of load a building must be designed for.
Answer: Any three of dead load, live (imposed) load, wind, snow, earthquake, temperature effects, soil or water pressure, accidental loads.

2. A simply supported beam of span 5 m carries 3 kN/m. What are the reactions and the maximum moment?
Answer: Reactions = 3 × 5 / 2 = 7.5 kN each; maximum moment = 3 × 5² / 8 = 9.375 kN·m.

3. Why is an I-beam more efficient than a solid rectangle of the same weight?
Answer: It puts most material far from the neutral axis, giving a larger second moment of area and section modulus for the same area.

4. A 4 m beam carries a 6 kN point load at midspan. What is the maximum moment?
Answer: PL/4 = 6 × 4 / 4 = 6 kN·m.

5. What happens to the Euler buckling load if a column's length is tripled?
Answer: It falls to one ninth, because it depends on 1/L².

6. A bar of area 50 mm² carries 10 kN. What is the stress?
Answer: 10,000 / 50 = 200 MPa.

7. Why are trusses made of triangles?
Answer: A triangle cannot change shape without a member changing length, so the frame is rigid and its members carry mainly tension or compression.

8. What is the difference between an ultimate and a serviceability limit state?
Answer: Ultimate limit states concern collapse or failure; serviceability limit states concern normal use, such as excessive deflection, vibration or cracking.

## Sources and further reading

- [Engineering Statics: Open and Interactive](https://open.umn.edu/opentextbooks/textbooks/1047): equilibrium, free-body diagrams, trusses and the method of joints and sections.
- [Venkataraman, Essential Mechanics: Statics and Strength of Materials](https://open.umn.edu/opentextbooks/textbooks/1494): stress, strain, bending, shear and deflection of beams.
- [MIT OpenCourseWare](https://ocw.mit.edu): introductory courses in structural mechanics and solid mechanics with lecture notes and problem sets.
- [International Code Council building codes](https://codes.iccsafe.org): how a model code specifies loads and structural requirements; check the code your authority adopts.
- [English Wikipedia](https://en.wikipedia.org): articles on "Euler–Bernoulli beam theory", "Buckling", "Truss", "Hooke's law" and "Limit state design".
