---
title: Trigonometry
subject: 0541/geometry
order: 2
levels: [3]
sources: [active-calculus, wikibooks, proofwiki, wikipedia-en]
further_reading: [mit-ocw]
---
# Trigonometry

Trigonometry links angles to lengths. It began as a tool for astronomy, surveying and navigation, where distances that cannot be measured directly are found from angles that can. Today the same functions describe anything that repeats in cycles: sound waves, alternating current, tides, seasons and the motion of a spring. This lesson starts with sine, cosine and tangent in right-angled triangles, extends them to angles of any size using the unit circle, introduces radians, studies the graphs and equations of trigonometric functions, develops the sine and cosine rules for any triangle, and finishes with the main identities. It assumes you are comfortable with Pythagoras' theorem, similar triangles and basic algebra.

## Sine, cosine and tangent in right-angled triangles

Take a right-angled triangle and choose one of its acute angles, θ. Name the sides relative to that angle:

- the **hypotenuse** is the longest side, opposite the right angle;
- the **opposite** side is across from θ;
- the **adjacent** side is next to θ but is not the hypotenuse.

Because all right-angled triangles with the same angle θ are similar, the ratios of their sides depend only on θ, not on the triangle's size. These ratios are given names:

`sin θ = opposite / hypotenuse`
`cos θ = adjacent / hypotenuse`
`tan θ = opposite / adjacent`

A common memory aid is SOH CAH TOA. Notice that tan θ = sin θ / cos θ.

To find a side, pick the ratio that links the side you know with the side you want. To find an angle, use the **inverse** functions on a calculator, written sin⁻¹, cos⁻¹, tan⁻¹ (or arcsin, arccos, arctan). For example, in a triangle with opposite 3 and adjacent 4, tan θ = 0.75 and θ = tan⁻¹(0.75) ≈ 36.87°.

Some angles have **exact values** that come from two simple triangles. Half of an equilateral triangle with side 2 has sides 1, √3 and 2 and angles 30°, 60°, 90°. A right-angled isosceles triangle with shorter sides 1 has hypotenuse √2 and angles 45°.

| θ | sin θ | cos θ | tan θ |
|---|---|---|---|
| 0° | 0 | 1 | 0 |
| 30° | 1/2 | √3/2 | 1/√3 |
| 45° | √2/2 | √2/2 | 1 |
| 60° | √3/2 | 1/2 | √3 |
| 90° | 1 | 0 | undefined |

Problems often involve an **angle of elevation** (looking up from the horizontal) or an **angle of depression** (looking down from the horizontal). Always draw a diagram and mark the right angle.

## The unit circle and angles of any size

Triangle definitions only work for angles between 0° and 90°. To extend them, use the **unit circle**: the circle of radius 1 centred at the origin. Measure an angle θ anticlockwise from the positive x-axis, and let P be the point where the angle's arm meets the circle. Then define:

`cos θ = x-coordinate of P`
`sin θ = y-coordinate of P`
`tan θ = y / x` (when x ≠ 0)

For acute angles this agrees with the triangle definitions, because the hypotenuse is 1. But it now works for any angle, including obtuse, reflex, negative (measured clockwise) and angles beyond 360°.

The signs depend on the quadrant:

| Quadrant | Angles | sin | cos | tan |
|---|---|---|---|---|
| I | 0° to 90° | + | + | + |
| II | 90° to 180° | + | − | − |
| III | 180° to 270° | − | − | + |
| IV | 270° to 360° | − | + | − |

Each angle has a **reference angle**, its acute angle to the x-axis, which gives the size of the value; the quadrant gives the sign. For instance, 210° is in quadrant III with reference angle 30°, so sin 210° = −1/2. Similarly cos 300° = cos 60° = 1/2 and tan 135° = −tan 45° = −1.

Two important patterns follow from symmetry: sin(180° − θ) = sin θ and cos(−θ) = cos θ. And since P is on a circle of radius 1, Pythagoras gives at once the most important identity of all, sin²θ + cos²θ = 1.

## Radians

Degrees are a human choice (360 per turn probably comes from ancient Babylonian astronomy). Mathematics uses a more natural unit, the **radian**. One radian is the angle at the centre of a circle that cuts off an arc equal in length to the radius.

Since a full circumference is 2πr, a full turn is 2π radians:

`360° = 2π radians`, so `180° = π radians` and `1 radian ≈ 57.30°`.

To convert degrees to radians multiply by π/180; to convert radians to degrees multiply by 180/π. So 30° = π/6, 90° = π/2, 135° = 3π/4, and 5π/4 = 225°.

Radians make circle formulas very clean. For a sector of radius r and angle θ in radians:

- arc length `s = rθ`
- sector area `A = (1/2) r² θ`

The real reason radians matter is calculus: the derivative of sin x is cos x only when x is measured in radians. In degrees, awkward factors of π/180 appear everywhere. From this point on in mathematics, assume radians unless degrees are shown.

## Graphs of the trigonometric functions

As θ goes round the unit circle, sin θ and cos θ oscillate smoothly between −1 and 1, repeating every 360° (2π). A function that repeats like this is **periodic**, and the length of one cycle is its **period**.

- y = sin x starts at 0, rises to 1 at 90°, returns to 0 at 180°, falls to −1 at 270°, and is back at 0 at 360°.
- y = cos x has the same wave shape shifted 90° to the left: it starts at 1.
- y = tan x has period 180°. It passes through 0 at 0° and 180°, and it has vertical asymptotes at 90°, 270° and so on, where cos x = 0.

The general sine wave is `y = A sin(B(x − C)) + D`:

- |A| is the **amplitude**, the height from the centre line to a peak;
- the period is 360°/B (or 2π/B in radians);
- C is the horizontal shift (phase shift);
- D is the vertical shift, giving the centre line y = D.

For example, y = 3 sin(2x) + 1 has amplitude 3, period 180°, and oscillates between −2 and 4. Models of tides or of daylight hours through the year take exactly this form.

## Solving trigonometric equations

Because the functions are periodic, a trigonometric equation usually has many solutions. A calculator's inverse function gives only one, the **principal value**; the others come from symmetry and periodicity.

For sin x = k in 0° ≤ x < 360°: find x₁ = sin⁻¹(k); the second solution is 180° − x₁ (then add 360° to any negative answer). For cos x = k: the solutions are x₁ = cos⁻¹(k) and 360° − x₁. For tan x = k: x₁ and x₁ + 180°.

Example: cos x = −1/2 in 0° ≤ x < 360°. The reference angle is 60°, and cosine is negative in quadrants II and III, so x = 120° or 240°.

When the angle is multiplied, widen the interval first. To solve sin 2x = √3/2 for 0° ≤ x < 360°, let u = 2x with 0° ≤ u < 720°. Then u = 60°, 120°, 420°, 480°, so x = 30°, 60°, 210°, 240°.

Some equations are quadratic in disguise. 2 sin²x − sin x − 1 = 0 factorises as (2 sin x + 1)(sin x − 1) = 0, so sin x = −1/2 (x = 210°, 330°) or sin x = 1 (x = 90°).

## The sine and cosine rules

For a triangle that is *not* right-angled, label the sides a, b, c opposite the angles A, B, C.

**The sine rule:**

`a / sin A = b / sin B = c / sin C`

Use it when you know a side and its opposite angle plus one other side or angle. It follows from dropping a perpendicular from one corner and writing its length in two ways.

**The cosine rule:**

`c² = a² + b² − 2ab cos C`

Use it when you know two sides and the angle between them (to find the third side), or all three sides (to find an angle, using the rearranged form cos C = (a² + b² − c²)/(2ab)). When C = 90°, cos C = 0 and the rule becomes Pythagoras' theorem, so it is Pythagoras with a correction term for non-right angles.

**Area of a triangle:**

`area = (1/2) ab sin C`

This is the familiar (1/2) × base × height, since the height of the triangle above side a is b sin C.

**The ambiguous case.** When you use the sine rule to find an angle, sin B = k has two possible answers between 0° and 180°: B and 180° − B. If both are compatible with the angles already known (their sum with the known angle is under 180°), there are two different triangles that fit the data. This is the "SSA" situation that fails as a congruence test in geometry.

## Trigonometric identities

An **identity** is true for every value of the variable, unlike an equation, which is true only for particular values. The essential identities are:

- `sin²θ + cos²θ = 1` (from the unit circle and Pythagoras)
- `tan θ = sin θ / cos θ`
- `1 + tan²θ = sec²θ`, where sec θ = 1/cos θ (divide the first identity by cos²θ)

The **compound angle formulas** give values for sums and differences of angles:

- `sin(A ± B) = sin A cos B ± cos A sin B`
- `cos(A ± B) = cos A cos B ∓ sin A sin B`

For example, sin 75° = sin(45° + 30°) = (√2/2)(√3/2) + (√2/2)(1/2) = (√6 + √2)/4 ≈ 0.9659.

Setting A = B gives the **double angle formulas**:

- `sin 2A = 2 sin A cos A`
- `cos 2A = cos²A − sin²A = 2cos²A − 1 = 1 − 2 sin²A`

To **prove** an identity, start from one side (usually the more complicated one) and transform it step by step into the other. Do not treat it like an equation by doing things to both sides at once, since that can assume what you are trying to prove.

## Worked examples

**Example 1: angle of elevation.** From a point 40 m from the base of a building on level ground, the angle of elevation of the top is 35°. How tall is the building?

1. The building is opposite the angle; the 40 m distance is adjacent.
2. tan 35° = h / 40, so h = 40 tan 35°.
3. tan 35° ≈ 0.7002, so h ≈ 28.0 m.

**Example 2: cosine rule for a side.** In triangle ABC, a = 7, b = 8 and C = 60°. Find c and the area.

1. c² = 7² + 8² − 2 × 7 × 8 × cos 60° = 49 + 64 − 112 × 0.5 = 57.
2. c = √57 ≈ 7.55.
3. Area = (1/2) × 7 × 8 × sin 60° = 28 × (√3/2) = 14√3 ≈ 24.25.

**Example 3: cosine rule for an angle.** A triangle has sides 5, 7 and 8. Find the angle opposite the side of length 7.

1. cos θ = (5² + 8² − 7²)/(2 × 5 × 8) = (25 + 64 − 49)/80 = 40/80 = 0.5.
2. θ = cos⁻¹(0.5) = 60°.

**Example 4: the ambiguous case.** In triangle ABC, a = 10, A = 40° and b = 12. Find B.

1. Sine rule: sin B = 12 sin 40° / 10 ≈ 12 × 0.6428 / 10 ≈ 0.7713.
2. B ≈ 50.5° or B ≈ 180° − 50.5° = 129.5°.
3. Check each: 40° + 50.5° < 180° and 40° + 129.5° = 169.5° < 180°, so both are possible. There are two triangles, with C ≈ 89.5° or C ≈ 10.5°.

**Example 5: radians.** A sector has radius 8 cm and angle 1.2 radians. Find its arc length and area.

1. Arc length s = rθ = 8 × 1.2 = 9.6 cm.
2. Area = (1/2) × 8² × 1.2 = 38.4 cm².

**Example 6: proving an identity.** Show that (1 − cos 2x)/sin 2x = tan x.

1. Use 1 − cos 2x = 2 sin²x on the top.
2. Use sin 2x = 2 sin x cos x on the bottom.
3. The left side becomes 2 sin²x / (2 sin x cos x) = sin x / cos x = tan x, as required (for x where sin 2x ≠ 0).

## Common mistakes

- Having the calculator in the wrong mode: degrees when the question uses radians, or the reverse.
- Labelling opposite and adjacent relative to the wrong angle.
- Giving only the calculator's principal value when an equation has several solutions in the interval.
- Forgetting the ambiguous case when using the sine rule to find an angle.
- Using the cosine rule with an angle that is not between the two given sides.
- Writing sin⁻¹x as 1/sin x. The inverse function and the reciprocal are different.
- Writing sin²x to mean sin(x²); it means (sin x)².
- Treating sin as a number that can be cancelled: sin 2x / sin x is not 2 (it is 2 cos x).
- Proving an identity by working on both sides at once as if it were an equation.

## Key terms

- **Hypotenuse**: the side opposite the right angle.
- **Sine, cosine, tangent**: the ratios opposite/hypotenuse, adjacent/hypotenuse and opposite/adjacent, extended to all angles by the unit circle.
- **Unit circle**: the circle of radius 1 centred at the origin, used to define trigonometric functions for all angles.
- **Reference angle**: the acute angle between an angle's arm and the x-axis.
- **Radian**: the angle subtending an arc equal in length to the radius; π radians = 180°.
- **Period**: the length of one complete cycle of a periodic function.
- **Amplitude**: the distance from the centre line of a wave to a peak.
- **Principal value**: the single value returned by an inverse trigonometric function.
- **Sine rule**: a/sin A = b/sin B = c/sin C.
- **Cosine rule**: c² = a² + b² − 2ab cos C.
- **Identity**: an equation true for all values of its variable.
- **Compound angle formula**: an expression for sin or cos of a sum or difference of angles.

## Check yourself

1. A ramp rises 1.5 m over a horizontal distance of 12 m. What angle does it make with the ground?
Answer: tan⁻¹(1.5/12) = tan⁻¹(0.125) ≈ 7.13°.

2. Give the exact values of sin 150°, cos 225° and tan 330°.
Answer: 1/2, −√2/2 and −1/√3.

3. Convert 72° to radians and 7π/6 radians to degrees.
Answer: 72 × π/180 = 2π/5; 7π/6 × 180/π = 210°.

4. State the amplitude, period and range of y = 2 cos(3x) − 1 (x in degrees).
Answer: amplitude 2, period 120°, range −3 ≤ y ≤ 1.

5. Solve tan x = √3 for 0° ≤ x < 360°.
Answer: x = 60° or 240°.

6. In a triangle, A = 30°, B = 45° and a = 20. Find b.
Answer: b = 20 sin 45° / sin 30° = 20 × 0.7071 / 0.5 ≈ 28.28 (exactly 20√2).

7. Two sides of a triangle are 9 cm and 11 cm with an included angle of 50°. Find its area.
Answer: (1/2) × 9 × 11 × sin 50° ≈ 37.92 cm².

8. Use a compound angle formula to find the exact value of cos 15°.
Answer: cos(45° − 30°) = (√2/2)(√3/2) + (√2/2)(1/2) = (√6 + √2)/4 ≈ 0.9659.

## Sources and further reading

- [Matt Boelkins, Active Calculus](https://activecalculus.org): sections on the sine and cosine functions show why radians are used and how these functions behave under differentiation.
- [Wikibooks](https://en.wikibooks.org): the open trigonometry textbook works through the unit circle, graphs, the sine and cosine rules and identities with exercises.
- [ProofWiki](https://proofwiki.org): proofs of the sine rule, the cosine rule, the compound angle formulas and the double angle formulas.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles on trigonometric functions, the radian, trigonometric identities and the history of trigonometry.
- [MIT OpenCourseWare](https://ocw.mit.edu): single-variable calculus courses that use trigonometric functions throughout.
