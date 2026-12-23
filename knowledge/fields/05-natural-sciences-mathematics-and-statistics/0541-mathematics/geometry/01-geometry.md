---
title: Geometry
subject: 0541/geometry
order: 1
levels: [2, 3]
sources: [wikibooks, proofwiki, wikipedia-en]
further_reading: [mit-ocw]
---
# Geometry

Geometry is the mathematics of shape, size and position. It began with practical problems such as measuring land and building structures, and it was the first branch of mathematics organised as a chain of proofs from a few basic assumptions, most famously in Euclid's *Elements* (around 300 BCE). This lesson covers angles and parallel lines, triangles and polygons, circles and their theorems, Pythagoras' theorem, area and volume, similarity and congruence, transformations, and coordinate geometry, which joins geometry to algebra. Along the way it shows why the main results are true, not just what they say.

## Angles and parallel lines

An **angle** measures an amount of turn and is usually given in **degrees**, with a full turn equal to 360°. Angles are named by size:

| Type | Size |
|---|---|
| acute | less than 90° |
| right | exactly 90° |
| obtuse | between 90° and 180° |
| straight | exactly 180° |
| reflex | between 180° and 360° |

Three basic facts follow from the definition of a turn:

- Angles on a straight line add up to 180°.
- Angles around a point add up to 360°.
- **Vertically opposite** angles, formed where two straight lines cross, are equal.

When a line (a **transversal**) crosses two **parallel** lines, it makes eight angles that come in matching groups:

- **Corresponding angles** (in the same position at each crossing, an "F" shape) are equal.
- **Alternate angles** (on opposite sides of the transversal, between the parallel lines, a "Z" shape) are equal.
- **Co-interior angles** (on the same side, between the lines, a "C" or "U" shape) add up to 180°.

These rules work in reverse too: if alternate angles are equal, the lines must be parallel. That is how you prove two lines are parallel.

## Triangles and polygons

**The angles in a triangle add up to 180°.** To see why, draw a line through one corner parallel to the opposite side. The two alternate angles formed equal the other two angles of the triangle, and together with the angle at that corner they make a straight line, which is 180°.

A consequence is the **exterior angle** rule: an exterior angle of a triangle (made by extending one side) equals the sum of the two opposite interior angles.

Triangles are classified by sides (equilateral: all equal; isosceles: two equal, with the two base angles equal; scalene: none equal) and by angles (acute, right, obtuse).

Two triangles are **congruent** (identical in shape and size) if they match by any of these tests: **SSS** (three sides), **SAS** (two sides and the angle between them), **ASA** or **AAS** (two angles and a corresponding side), or **RHS** (right angle, hypotenuse and one other side). Note that "SSA", two sides and an angle not between them, is *not* enough in general.

A **polygon** is a closed shape with straight sides. Any polygon with n sides can be split from one corner into n − 2 triangles, so:

`sum of interior angles = (n − 2) × 180°`

The exterior angles of any convex polygon, one at each corner, add up to 360°, since walking round the shape you make one full turn. For a **regular** polygon (all sides and angles equal), each exterior angle is 360°/n and each interior angle is 180° minus that.

| Polygon | Sides | Interior angle sum | Each interior angle if regular |
|---|---|---|---|
| triangle | 3 | 180° | 60° |
| quadrilateral | 4 | 360° | 90° |
| pentagon | 5 | 540° | 108° |
| hexagon | 6 | 720° | 120° |
| octagon | 8 | 1080° | 135° |

Special quadrilaterals include the square, rectangle, parallelogram (opposite sides parallel and equal), rhombus (four equal sides), trapezium (in American usage "trapezoid", one pair of parallel sides) and kite.

## Circles

A **circle** is the set of points at a fixed distance, the **radius** r, from a centre. The **diameter** d = 2r. A **chord** joins two points on the circle; a **tangent** touches it at exactly one point; an **arc** is part of the circumference; a **sector** is a "pizza slice" between two radii; a **segment** is the region between a chord and an arc.

The ratio of any circle's circumference to its diameter is the same constant, **π ≈ 3.14159**, an irrational number. Hence:

- circumference C = πd = 2πr
- area A = πr²
- for a sector with angle θ degrees: arc length = (θ/360) × 2πr and sector area = (θ/360) × πr²

The main **circle theorems** are:

1. The angle at the centre is twice the angle at the circumference standing on the same arc.
2. The angle in a semicircle is a right angle (a special case of theorem 1, since the angle at the centre is 180°).
3. Angles at the circumference standing on the same arc (in the same segment) are equal.
4. Opposite angles of a **cyclic quadrilateral** (all four corners on a circle) add up to 180°.
5. A tangent is perpendicular to the radius at the point of contact.
6. The two tangents drawn from an outside point are equal in length.
7. The perpendicular from the centre to a chord bisects the chord.

Most of these can be proved by drawing radii, which creates isosceles triangles, and using the angle facts above. Proofs are collected on ProofWiki and in open geometry textbooks.

## Pythagoras' theorem

In a right-angled triangle with shorter sides a and b and **hypotenuse** c (the longest side, opposite the right angle):

`a² + b² = c²`

The result is named after the Greek thinker Pythagoras, but the relationship was known much earlier: Babylonian clay tablets list sets of numbers that fit it. Euclid's *Elements* gives a formal proof.

One of the simplest proofs is by rearrangement. Take a large square of side a + b. Place four copies of the triangle inside it so their hypotenuses form a tilted square of side c in the middle. The big square's area is (a + b)² = a² + 2ab + b². It is also the four triangles plus the middle square: 4 × (ab/2) + c² = 2ab + c². Setting these equal gives a² + b² = c².

The **converse** is also true: if a² + b² = c² then the triangle has a right angle. Builders have long used the 3-4-5 triangle to set out right angles. Whole-number solutions such as (3, 4, 5), (5, 12, 13) and (8, 15, 17) are called **Pythagorean triples**.

In three dimensions, apply the theorem twice. A box with edges a, b and c has a space diagonal of length √(a² + b² + c²). For a 3 × 4 × 12 box, that is √(9 + 16 + 144) = √169 = 13.

## Area and volume

**Area** measures the amount of flat surface, in square units. Each formula below can be derived from the rectangle by cutting and rearranging.

| Shape | Area |
|---|---|
| rectangle | length × width |
| triangle | (1/2) × base × perpendicular height |
| parallelogram | base × perpendicular height |
| trapezium | (1/2) × (sum of parallel sides) × height |
| circle | πr² |

A parallelogram can be turned into a rectangle by cutting a triangle off one end and moving it to the other, so it has the same area as a rectangle with the same base and height. A triangle is half a parallelogram.

**Volume** measures space in cubic units. A **prism** has the same cross-section all the way through, so its volume is cross-section area × length. A cylinder is a prism with a circular cross-section.

| Solid | Volume | Surface area |
|---|---|---|
| cuboid | l × w × h | 2(lw + lh + wh) |
| cylinder | πr²h | 2πr² + 2πrh |
| cone | (1/3)πr²h | πr² + πrl (l = slant height) |
| pyramid | (1/3) × base area × h | sum of the faces |
| sphere | (4/3)πr³ | 4πr² |

A cone or pyramid holds exactly one third as much as the prism or cylinder with the same base and height. This can be shown with calculus or, for pyramids, by fitting three equal pyramids together into a prism.

Keep units consistent: 1 m = 100 cm, but 1 m² = 10,000 cm² and 1 m³ = 1,000,000 cm³. One litre is 1,000 cm³.

## Similarity and congruence

Two shapes are **similar** if one is an enlargement of the other: corresponding angles are equal and corresponding lengths are in the same ratio, the **scale factor** k. Two triangles are similar if their angles match (two pairs of equal angles is enough, since the third then matches automatically).

If lengths are multiplied by k:

- areas are multiplied by k²
- volumes are multiplied by k³

The reason: area involves two lengths multiplied together, and volume involves three. Doubling every length of a cube multiplies its surface area by 4 and its volume by 8. This fact explains a lot in science, for example why large animals lose heat more slowly relative to their size: volume grows faster than surface area.

Congruent shapes are similar with scale factor 1.

## Transformations

A **transformation** moves or changes a shape according to a rule.

- **Translation**: slides every point the same distance in the same direction, described by a vector such as (3, −2), meaning 3 right and 2 down.
- **Reflection**: flips the shape in a mirror line, such as the y-axis or the line y = x. Each point and its image are the same distance from the line, on opposite sides.
- **Rotation**: turns the shape about a fixed centre through a given angle, with a direction (by convention anticlockwise is positive).
- **Enlargement**: scales the shape from a centre by a scale factor k. If k is negative the image is on the opposite side of the centre and upside down; if 0 < k < 1 the image is smaller.

Translations, reflections and rotations are **isometries**: they keep lengths and angles, so the image is congruent to the original. Enlargements keep angles but not lengths, so the image is similar. A shape has **line symmetry** if a reflection maps it to itself and **rotational symmetry** of order n if n different rotations (including the full turn) do.

## Coordinate geometry

Placing shapes on x–y axes lets algebra answer geometric questions. For points A(x₁, y₁) and B(x₂, y₂):

- **Distance:** AB = √((x₂ − x₁)² + (y₂ − y₁)²), which is just Pythagoras.
- **Midpoint:** ((x₁ + x₂)/2, (y₁ + y₂)/2).
- **Gradient:** (y₂ − y₁)/(x₂ − x₁); parallel lines share a gradient, and perpendicular gradients multiply to −1.

A circle with centre (a, b) and radius r is the set of points at distance r from the centre, so by the distance formula its equation is:

`(x − a)² + (y − b)² = r²`

For instance, the distance from (1, 6) to (7, −2) is √(36 + 64) = 10 and the midpoint is (4, 2).

## Worked examples

**Example 1: regular polygon.** Find each interior angle of a regular octagon.

1. Interior angle sum: (8 − 2) × 180° = 1,080°.
2. Each angle: 1,080° ÷ 8 = 135°.
3. Check with exterior angles: 360° ÷ 8 = 45°, and 180° − 45° = 135°.

**Example 2: Pythagoras.** A 5 m ladder leans against a wall with its foot 1.4 m from the wall. How high up the wall does it reach?

1. The ladder is the hypotenuse: h² + 1.4² = 5².
2. h² = 25 − 1.96 = 23.04.
3. h = √23.04 = 4.8 m.

**Example 3: cone.** A cone has base radius 3 cm and height 4 cm. Find its volume and curved surface area.

1. Volume = (1/3) × π × 3² × 4 = 12π ≈ 37.70 cm³.
2. Slant height by Pythagoras: l = √(3² + 4²) = 5 cm.
3. Curved surface area = πrl = π × 3 × 5 = 15π ≈ 47.12 cm².

**Example 4: similar solids.** Two similar bottles have heights 10 cm and 15 cm. The smaller holds 400 ml. How much does the larger hold?

1. Length scale factor k = 15/10 = 1.5.
2. Volume scale factor k³ = 1.5³ = 3.375.
3. Larger volume = 400 × 3.375 = 1,350 ml.

**Example 5: equation of a circle.** Find the equation of the circle with centre (2, −1) that passes through (5, 3).

1. Radius = distance from (2, −1) to (5, 3) = √(3² + 4²) = 5.
2. Equation: (x − 2)² + (y + 1)² = 25.
3. Check (5, 3): 9 + 16 = 25.

**Example 6: sector.** A sector of a circle of radius 5 cm has angle 72°. Find its arc length and area.

1. Fraction of the circle: 72/360 = 1/5.
2. Arc length = (1/5) × 2π × 5 = 2π ≈ 6.28 cm.
3. Area = (1/5) × π × 25 = 5π ≈ 15.71 cm².

## Common mistakes

- Using the slant height instead of the perpendicular height in area and volume formulas.
- Applying Pythagoras to a triangle that has no right angle, or putting the hypotenuse on the wrong side of the equation.
- Using the scale factor k for areas or volumes instead of k² or k³.
- Mixing up radius and diameter in circle formulas.
- Converting area or volume units with the length factor (1 m² is 10,000 cm², not 100 cm²).
- Assuming two lines are parallel because they look parallel; give a reason based on angles.
- Treating SSA as a congruence test.
- Forgetting the 1/3 in cone and pyramid volumes.

## Key terms

- **Transversal**: a line crossing two or more other lines.
- **Alternate angles**: equal angles on opposite sides of a transversal between parallel lines.
- **Polygon**: a closed plane shape with straight sides.
- **Congruent**: identical in shape and size.
- **Similar**: same shape, with lengths in a fixed ratio.
- **Hypotenuse**: the side opposite the right angle in a right-angled triangle.
- **Chord**: a straight line joining two points on a circle.
- **Tangent**: a line touching a circle at exactly one point.
- **Sector**: the region of a circle between two radii and an arc.
- **Cyclic quadrilateral**: a quadrilateral whose four vertices lie on a circle.
- **Prism**: a solid with the same cross-section along its length.
- **Isometry**: a transformation that preserves lengths and angles.
- **Scale factor**: the number by which lengths are multiplied in an enlargement.

## Check yourself

1. Each exterior angle of a regular polygon is 24°. How many sides does it have?
Answer: 360 ÷ 24 = 15 sides.

2. Find each interior angle of a regular 20-sided polygon.
Answer: (20 − 2) × 180° ÷ 20 = 162°.

3. Is a triangle with sides 7, 24 and 25 right-angled?
Answer: yes, because 7² + 24² = 49 + 576 = 625 = 25².

4. In a cyclic quadrilateral one angle is 112°. What is the opposite angle?
Answer: 180° − 112° = 68°.

5. Find the volume of a cylinder with radius 2 m and height 10 m.
Answer: π × 4 × 10 = 40π ≈ 125.66 m³.

6. A trapezium has parallel sides 5 cm and 9 cm and height 4 cm. Find its area.
Answer: (1/2) × (5 + 9) × 4 = 28 cm².

7. Two similar triangles have areas 20 cm² and 45 cm². What is the ratio of their corresponding sides?
Answer: area ratio 45/20 = 2.25 = 1.5², so the sides are in ratio 1 : 1.5, or 2 : 3.

8. Find the radius and centre of the circle x² + y² − 6x + 4y − 12 = 0.
Answer: completing the square, (x − 3)² + (y + 2)² = 25, so centre (3, −2) and radius 5.

## Sources and further reading

- [Wikibooks](https://en.wikibooks.org): open geometry textbooks covering Euclidean geometry, circle theorems and transformations with diagrams.
- [ProofWiki](https://proofwiki.org): proofs of Pythagoras' theorem, the angle sum of a triangle, the inscribed angle theorem and the congruence tests.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles on Euclid's *Elements*, the history of Pythagoras' theorem and the formulas for areas and volumes.
- [MIT OpenCourseWare](https://ocw.mit.edu): materials on analytic geometry and on geometry's role in calculus and physics.
