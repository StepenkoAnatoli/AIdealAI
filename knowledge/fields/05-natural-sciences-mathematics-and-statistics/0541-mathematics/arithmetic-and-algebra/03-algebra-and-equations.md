---
title: Algebra and Equations
subject: 0541/arithmetic-and-algebra
order: 3
levels: [2, 3]
sources: [wikibooks, proofwiki, wikipedia-en]
further_reading: [mit-ocw]
---
# Algebra and Equations

Algebra is arithmetic with letters standing for numbers. Using letters lets us state rules that hold for every number at once, write formulas, and find unknown quantities by solving equations. This lesson covers the language of algebraic expressions (terms, like terms, expanding and factorising), solving linear equations, rearranging formulas, solving pairs of simultaneous equations, solving quadratic equations by factorising, completing the square and the quadratic formula, and solving inequalities. These skills are the working tools of science, engineering, economics and computing, and nearly every later topic in mathematics assumes them.

## Expressions, terms and the rules of algebra

A **variable** is a letter that stands for a number that can change or is not yet known. An **expression** combines numbers, variables and operations, such as `3x² − 5x + 2`. It has no equals sign. The separate parts joined by + or − are **terms**: here 3x², −5x and 2. The number in front of a variable is its **coefficient** (3 and −5 here), and a term without a variable is a **constant**.

Conventions: `3x` means 3 × x, `xy` means x × y, and `x²` means x × x. Note that 3x² means 3 × (x²), not (3x)².

**Like terms** have exactly the same variable part, so they can be combined: 4a + 7a = 11a, and 5x²y − 2x²y = 3x²y. But 3x and 3x² are not like terms and cannot be combined, just as 3 apples and 3 boxes of apples are different things.

**Substitution** means replacing variables with numbers. If x = −2, then 3x² − 5x + 2 = 3 × 4 − 5 × (−2) + 2 = 12 + 10 + 2 = 24. Brackets around negative values prevent sign errors.

**Expanding** removes brackets using the distributive law, a(b + c) = ab + ac:

- 4(2x − 3) = 8x − 12
- −2(x − 5) = −2x + 10 (the minus sign multiplies both terms)
- (2x − 3)(x + 5) = 2x² + 10x − 3x − 15 = 2x² + 7x − 15 (every term in the first bracket multiplies every term in the second)
- (x + 4)² = (x + 4)(x + 4) = x² + 8x + 16, **not** x² + 16

**Factorising** is the reverse: writing an expression as a product.

- Take out a common factor: 6x² + 9x = 3x(2x + 3).
- Quadratics x² + bx + c: find two numbers that multiply to c and add to b. For x² + 7x + 12, the numbers 3 and 4 work, so it equals (x + 3)(x + 4).
- Difference of two squares: a² − b² = (a − b)(a + b), so x² − 9 = (x − 3)(x + 3).
- When the x² coefficient is not 1, as in 6x² + x − 2, look for factors of 6 × (−2) = −12 that add to 1: these are 4 and −3. Split the middle term: 6x² + 4x − 3x − 2 = 2x(3x + 2) − 1(3x + 2) = (2x − 1)(3x + 2).

Always check a factorisation by expanding it again.

## Linear equations

An **equation** states that two expressions are equal. Solving it means finding the value or values of the variable that make it true. A **linear equation** has the variable only to the first power, such as 4x − 7 = 2x + 9.

The key idea is **balance**: whatever you do to one side, do to the other, and the equation stays true. Use inverse operations to undo what has been done to x.

`4x − 7 = 2x + 9`
- Subtract 2x from both sides: 2x − 7 = 9.
- Add 7 to both sides: 2x = 16.
- Divide both sides by 2: x = 8.
- Check: left side 4 × 8 − 7 = 25; right side 2 × 8 + 9 = 25.

With **brackets**, expand first. With **fractions**, multiply every term on both sides by the lowest common denominator to clear them:

`(2x + 1)/3 = (x + 4)/2`

Multiply both sides by 6: 2(2x + 1) = 3(x + 4), so 4x + 2 = 3x + 12, giving x = 10. Check: 21/3 = 7 and 14/2 = 7.

An identity, such as 2(x + 3) = 2x + 6, is true for every x. An equation such as x + 1 = x + 2 has no solution, because it simplifies to the false statement 1 = 2.

## Rearranging formulas

A formula links several variables. **Changing the subject** means rearranging it so a different variable stands alone. The steps are the same as for solving an equation.

From v = u + at, make t the subject: subtract u to get v − u = at, then divide by a to get t = (v − u)/a.

From A = πr², make r the subject: divide by π, then take the positive square root, giving r = √(A/π). Here only the positive root makes sense because a radius is a length.

When the new subject appears twice, collect those terms on one side and factorise. From y = (x + 2)/(x − 1), make x the subject: multiply by (x − 1) to get yx − y = x + 2; collect x terms: yx − x = y + 2; factorise: x(y − 1) = y + 2; divide: x = (y + 2)/(y − 1).

## Simultaneous equations

Sometimes there are two unknowns and two equations that must both be true at the same time. Each linear equation in x and y is a straight line on a graph, and the solution is the point where the lines cross.

**Elimination.** Add or subtract the equations to get rid of one variable, scaling them first if needed.

x + y = 10 and x − y = 4. Adding gives 2x = 14, so x = 7; substituting back, y = 3.

**Substitution.** Make one variable the subject of one equation and substitute into the other. This is the only general method when one equation is not linear.

Solve x + y = 7 and x² + y² = 25. From the first, y = 7 − x. Substituting: x² + (7 − x)² = 25, so 2x² − 14x + 49 = 25, giving 2x² − 14x + 24 = 0, or x² − 7x + 12 = 0. Then (x − 3)(x − 4) = 0, so x = 3 (y = 4) or x = 4 (y = 3). Geometrically, the line cuts the circle of radius 5 at two points.

Two linear equations can also have **no solution** (parallel lines, such as x + y = 3 and x + y = 5) or **infinitely many** (the same line written twice, such as x + y = 3 and 2x + 2y = 6).

## Quadratic equations

A **quadratic equation** can be written as `ax² + bx + c = 0` with a ≠ 0. It can have two, one or no real solutions (also called roots).

**By factorising.** If a product is zero, one of its factors must be zero. So x² + 7x + 12 = 0 becomes (x + 3)(x + 4) = 0, and x = −3 or x = −4. Always rearrange so one side is zero first; x(x − 5) = 6 does *not* mean x = 6 or x − 5 = 6.

**By completing the square.** Rewrite the quadratic using a perfect square. Since (x + p)² = x² + 2px + p², we halve the x-coefficient:

`x² + 6x + 2 = (x + 3)² − 9 + 2 = (x + 3)² − 7`

Setting this to zero: (x + 3)² = 7, so x + 3 = ±√7 and x = −3 ± √7. These roots are irrational, which is why factorising with whole numbers was never going to work.

**By the quadratic formula.** Completing the square on the general equation ax² + bx + c = 0 gives a formula that always works:

`x = (−b ± √(b² − 4ac)) / (2a)`

The derivation: divide by a, move c/a across, add (b/2a)² to both sides, and take square roots. You can follow each step in an algebra textbook or on ProofWiki.

The quantity under the root, **the discriminant** `D = b² − 4ac`, tells you how many real roots there are before you calculate them:

| Discriminant | Real roots | Graph of y = ax² + bx + c |
|---|---|---|
| D > 0 | two different roots | crosses the x-axis twice |
| D = 0 | one repeated root | touches the x-axis |
| D < 0 | no real roots | misses the x-axis |

For example, x² − 4x + 7 = 0 has D = 16 − 28 = −12 < 0, so it has no real solutions.

## Inequalities

An **inequality** uses < (less than), > (greater than), ≤ (at most) or ≥ (at least). Its solution is usually a range of values, which can be shown on a number line with an open circle for < or > and a filled circle for ≤ or ≥.

Linear inequalities are solved like equations, with one crucial exception: **multiplying or dividing both sides by a negative number reverses the inequality sign.** The reason: 2 < 3, but −2 > −3.

`5 − 2x > 11`
- Subtract 5: −2x > 6.
- Divide by −2 and reverse the sign: x < −3.
- Check with x = −4: 5 + 8 = 13, which is greater than 11. Correct.

A **double inequality** such as −1 ≤ 2x + 3 < 9 is solved by doing the same thing to all three parts: subtract 3 to get −4 ≤ 2x < 6, then divide by 2 to get −2 ≤ x < 3.

**Quadratic inequalities** need a sketch. To solve x² − x − 6 < 0, factorise to (x − 3)(x + 2) < 0. The graph of y = (x − 3)(x + 2) is a U-shaped curve crossing the x-axis at −2 and 3; it lies below the axis between those points. So the solution is −2 < x < 3. For x² − x − 6 > 0 the answer would be the two outside pieces: x < −2 or x > 3.

## Worked examples

**Example 1: a linear equation with brackets.** Solve 3(x − 2) = 2x + 5.

1. Expand: 3x − 6 = 2x + 5.
2. Subtract 2x: x − 6 = 5.
3. Add 6: x = 11.
4. Check: 3(11 − 2) = 27 and 2 × 11 + 5 = 27.

**Example 2: simultaneous equations.** Solve 2x + 3y = 13 and 5x − y = 7.

1. From the second equation, y = 5x − 7.
2. Substitute into the first: 2x + 3(5x − 7) = 13, so 2x + 15x − 21 = 13.
3. Then 17x = 34 and x = 2.
4. Back-substitute: y = 5 × 2 − 7 = 3.
5. Check in the first equation: 2 × 2 + 3 × 3 = 4 + 9 = 13.

**Example 3: the quadratic formula.** Solve 2x² − 3x − 5 = 0.

1. Here a = 2, b = −3, c = −5.
2. Discriminant: b² − 4ac = 9 − 4 × 2 × (−5) = 9 + 40 = 49, so there are two roots, and since 49 is a perfect square they are rational.
3. x = (3 ± 7)/4, so x = 10/4 = 2.5 or x = −4/4 = −1.
4. Check x = 2.5: 2 × 6.25 − 7.5 − 5 = 12.5 − 12.5 = 0.

**Example 4: a word problem.** A rectangle's length is 4 cm more than its width, and its area is 60 cm². Find its dimensions.

1. Let the width be w cm; the length is w + 4.
2. Area: w(w + 4) = 60, so w² + 4w − 60 = 0.
3. Factorise: two numbers that multiply to −60 and add to 4 are 10 and −6, so (w + 10)(w − 6) = 0.
4. w = 6 or w = −10. A width cannot be negative, so w = 6.
5. The rectangle is 6 cm by 10 cm. Check: 6 × 10 = 60.

**Example 5: a quadratic inequality.** Find the values of x for which 3x² − 12x + 5 ≤ 0.

1. Solve 3x² − 12x + 5 = 0 with the formula: D = 144 − 60 = 84.
2. x = (12 ± √84)/6 = 2 ± √84/6. Since √84 ≈ 9.165, the roots are about 0.47 and 3.53.
3. The parabola opens upward, so it is at or below zero between the roots.
4. Solution: 2 − √84/6 ≤ x ≤ 2 + √84/6, roughly 0.47 ≤ x ≤ 3.53.

## Common mistakes

- Expanding (x + 4)² as x² + 16, forgetting the middle term 8x.
- Losing the sign when a negative multiplies a bracket: −2(x − 5) is −2x + 10, not −2x − 10.
- Combining unlike terms such as 3x + 3x² = 6x³.
- Doing something to only one term on a side, for example dividing just the first term by 2.
- Forgetting to reverse an inequality when multiplying or dividing by a negative.
- Setting each factor equal to a non-zero number: x(x − 5) = 6 must be rearranged to x² − 5x − 6 = 0 first.
- Dividing both sides by x, which can lose the solution x = 0. Factorise instead: x² = 3x gives x(x − 3) = 0, so x = 0 or 3.
- Writing the quadratic formula with the 2a under only part of the top; it divides the whole of −b ± √D.
- Forgetting the ± when taking a square root.

## Key terms

- **Variable**: a letter standing for a number that can vary or is unknown.
- **Expression**: a combination of numbers, variables and operations with no equals sign.
- **Coefficient**: the number multiplying a variable in a term.
- **Like terms**: terms with exactly the same variables and powers.
- **Expanding**: multiplying out brackets.
- **Factorising**: writing an expression as a product of factors.
- **Linear equation**: an equation in which the variable appears only to the power 1.
- **Simultaneous equations**: two or more equations that must hold at the same time.
- **Quadratic equation**: an equation of the form ax² + bx + c = 0 with a ≠ 0.
- **Discriminant**: b² − 4ac, which decides how many real roots a quadratic has.
- **Completing the square**: rewriting a quadratic as a(x + p)² + q.
- **Inequality**: a statement that one quantity is less than or greater than another.

## Check yourself

1. Factorise fully 12x²y − 18xy².
Answer: 6xy(2x − 3y).

2. Solve 7 − 3(x + 1) = 2x − 6.
Answer: 7 − 3x − 3 = 2x − 6 gives 4 − 3x = 2x − 6, so 10 = 5x and x = 2.

3. Make h the subject of V = (1/3)πr²h.
Answer: h = 3V/(πr²).

4. Solve the simultaneous equations 3x + 2y = 16 and x − 2y = 0.
Answer: adding gives 4x = 16, so x = 4 and y = 2.

5. Solve x² − 5x − 14 = 0.
Answer: (x − 7)(x + 2) = 0, so x = 7 or x = −2.

6. How many real roots does 4x² + 4x + 1 = 0 have? Find them.
Answer: D = 16 − 16 = 0, so one repeated root; (2x + 1)² = 0 gives x = −1/2.

7. Solve 4 − 3x ≥ 19.
Answer: −3x ≥ 15, so x ≤ −5 (sign reversed).

8. Solve x² > 9.
Answer: x < −3 or x > 3.

## Sources and further reading

- [Wikibooks](https://en.wikibooks.org): the open algebra textbooks work through expanding, factorising, equations and inequalities with exercises and answers.
- [ProofWiki](https://proofwiki.org): a careful proof of the quadratic formula and of the properties of inequalities.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles on elementary algebra, the quadratic equation, systems of linear equations and the history of algebra.
- [MIT OpenCourseWare](https://ocw.mit.edu): university-level algebra and precalculus materials for going further.
