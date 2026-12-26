---
title: Numbers and Arithmetic
subject: 0541/arithmetic-and-algebra
order: 1
levels: [1, 2]
sources: [wikibooks, proofwiki, wikipedia-en]
further_reading: [mit-ocw]
---
# Numbers and Arithmetic

Every part of mathematics rests on numbers and the rules for combining them. This lesson builds that base carefully: the main families of numbers (natural, integer, rational and real), how place value lets ten digits write any number, the agreed order in which operations are carried out, negative numbers, primes and factorisation, divisibility, powers and roots, and scientific notation for very large and very small quantities. These ideas look simple, but most mistakes made later in algebra, calculus and statistics trace back to a slip at this level, so it pays to understand them properly rather than just remember them.

## The families of numbers

Mathematicians sort numbers into families, each one larger than the last. Each new family was needed because some calculation could not be done inside the old one.

- **Natural numbers** are the counting numbers 1, 2, 3, 4, and so on. Some books include 0 and some do not; always check which convention a text uses. The symbol for this set is `N`. You can always add or multiply two natural numbers and get another natural number, but you cannot always subtract: 3 − 5 has no answer among the counting numbers.
- **Integers** fill that gap. They are the whole numbers ..., −3, −2, −1, 0, 1, 2, 3, ... and the set is written `Z` (from the German word *Zahlen*, "numbers"). Subtraction now always works, but division does not: 7 ÷ 2 is not an integer.
- **Rational numbers** are all numbers that can be written as a fraction `p/q` where p and q are integers and q is not 0. The set is written `Q` (for "quotient"). Every integer is rational, because 5 = 5/1. Written as decimals, rational numbers either stop (3/8 = 0.375) or repeat a block forever (1/3 = 0.333..., 1/7 = 0.142857142857...).
- **Real numbers**, written `R`, are all the points on a continuous number line. They include the rationals and also the **irrational** numbers, whose decimals never stop and never settle into a repeating block. Examples are √2 = 1.41421..., π = 3.14159... and e = 2.71828....

The families nest inside each other: every natural number is an integer, every integer is rational and every rational is real.

| Number | Natural? | Integer? | Rational? | Real? |
|---|---|---|---|---|
| 7 | yes | yes | yes | yes |
| −4 | no | yes | yes | yes |
| 2/3 | no | no | yes | yes |
| 0.25 | no | no | yes (= 1/4) | yes |
| √2 | no | no | no | yes |

A classical result, proved over two thousand years ago, is that √2 is irrational. The argument is a proof by contradiction: suppose √2 = p/q with the fraction in lowest terms. Squaring gives p² = 2q², so p² is even, which forces p to be even. Write p = 2k; then 4k² = 2q², so q² = 2k² and q is even too. But then p and q share the factor 2, contradicting "lowest terms". So no such fraction exists.

## Place value and number bases

Our everyday system is **base ten** (decimal). Only ten digits, 0 to 9, are used, and the value of a digit depends on its position. Moving one place to the left multiplies the value by ten; moving one place to the right divides it by ten.

For example, 4,307.25 means:

`4 × 1000 + 3 × 100 + 0 × 10 + 7 × 1 + 2 × 0.1 + 5 × 0.01`

The zero is essential: it holds the tens place empty, so that 4,307 is not confused with 437. Place value with a zero is one of the great inventions of mathematics; it is what makes written column addition and long multiplication possible.

Nothing forces the base to be ten. Computers work in **base two** (binary), where the only digits are 0 and 1 and each place is worth twice the one to its right: 1, 2, 4, 8, 16, ... So the binary number 1011 means 1 × 8 + 0 × 4 + 1 × 2 + 1 × 1 = 11 in decimal. Time still uses traces of base sixty: 60 seconds in a minute and 60 minutes in an hour.

## Order of operations

An expression such as 8 − 2 × 3 could mean (8 − 2) × 3 = 18 or 8 − (2 × 3) = 2. To avoid confusion, everyone agrees on one order:

1. **Brackets** first (innermost first).
2. **Powers and roots** (also called indices or exponents).
3. **Multiplication and division**, working from left to right.
4. **Addition and subtraction**, working from left to right.

Different countries use different memory aids, such as BIDMAS, BODMAS or PEMDAS, but they all describe the same rules. So 8 − 2 × 3 = 2.

Two points catch people out. First, multiplication does not come before division; they share a level and are done left to right. So 12 ÷ 4 × 3 = 3 × 3 = 9, not 12 ÷ 12 = 1. Second, a power applies only to what it is directly attached to. In −3², the power acts on the 3 only, so −3² = −9, whereas (−3)² = 9.

A fraction bar acts like brackets around its top and around its bottom: (6 + 4)/(7 − 2) = 10/5 = 2.

## Negative numbers

Negative numbers measure quantities below a reference point: temperatures below zero, debts, depths below sea level. On a number line they sit to the left of zero.

The rules for signs follow from keeping arithmetic consistent:

- Adding a negative is the same as subtracting: 9 + (−4) = 5.
- Subtracting a negative is the same as adding: 20 − (−6) = 26. If a debt of 6 is taken away, you are 6 better off.
- When multiplying or dividing, two signs that are the same give a positive result and two different signs give a negative one: (−4) × (−5) = 20, (−12) ÷ 3 = −4.

Why should a negative times a negative be positive? Look at the pattern −4 × 2 = −8, −4 × 1 = −4, −4 × 0 = 0. Each time the second number drops by 1, the answer rises by 4. Continuing the pattern, −4 × (−1) = 4 and −4 × (−5) = 20. Any other rule would break the distributive law, a × (b + c) = a × b + a × c, which the rest of algebra depends on.

## Divisibility, primes and factorisation

A whole number a **divides** b if b ÷ a leaves no remainder; we then say a is a **factor** of b and b is a **multiple** of a. Quick tests save time:

| Divisible by | Test | Example |
|---|---|---|
| 2 | last digit even | 4,572 |
| 3 | digit sum divisible by 3 | 4,572: 4+5+7+2 = 18 |
| 4 | last two digits divisible by 4 | 4,572: 72 = 4 × 18 |
| 5 | last digit 0 or 5 | 935 |
| 9 | digit sum divisible by 9 | 4,572: 18 = 2 × 9 |
| 10 | last digit 0 | 3,140 |
| 11 | alternating sum of digits divisible by 11 | 918,082: 2 − 8 + 0 − 8 + 1 − 9 = −22 |

A **prime number** is a natural number greater than 1 whose only factors are 1 and itself. The first primes are 2, 3, 5, 7, 11, 13, 17, 19, 23, 29. There are 25 primes below 100. The number 1 is not prime by definition, and 2 is the only even prime. A number greater than 1 that is not prime is **composite**.

The **Fundamental Theorem of Arithmetic** says every integer greater than 1 can be written as a product of primes in exactly one way, apart from the order of the factors. To find the prime factorisation, keep dividing by the smallest prime that works:

`360 = 2 × 180 = 2 × 2 × 90 = 2 × 2 × 2 × 45 = 2 × 2 × 2 × 3 × 15 = 2 × 2 × 2 × 3 × 3 × 5`

so 360 = 2³ × 3² × 5. A useful shortcut: to test whether n is prime you only need to try primes up to √n, because if n = a × b then one of a or b must be at most √n.

Euclid gave an elegant argument that there are infinitely many primes. Suppose there were only finitely many, p₁, p₂, ..., pₖ. Multiply them all together and add 1. The new number leaves remainder 1 when divided by every prime on the list, so its prime factors are not on the list, which contradicts the list being complete.

Prime factorisations make two common tasks easy:

- The **highest common factor** (HCF, also called greatest common divisor, GCD) of two numbers uses each shared prime to the *lower* power.
- The **lowest common multiple** (LCM) uses every prime that appears, each to the *higher* power.

For any two positive integers, HCF × LCM = the product of the two numbers.

## Powers and roots

A **power** is repeated multiplication: 2⁵ = 2 × 2 × 2 × 2 × 2 = 32. In aⁿ, a is the **base** and n is the **index** or **exponent**. The **laws of indices** follow from counting factors:

| Law | Example |
|---|---|
| aᵐ × aⁿ = aᵐ⁺ⁿ | 2³ × 2⁴ = 2⁷ = 128 |
| aᵐ ÷ aⁿ = aᵐ⁻ⁿ | 5⁶ ÷ 5⁴ = 5² = 25 |
| (aᵐ)ⁿ = aᵐⁿ | (3²)³ = 3⁶ = 729 |
| a⁰ = 1 (a ≠ 0) | 7⁰ = 1 |
| a⁻ⁿ = 1/aⁿ | 2⁻³ = 1/8 = 0.125 |
| a^(1/n) = the nth root of a | 27^(1/3) = 3 |
| a^(m/n) = (nth root of a)ᵐ | 16^(3/4) = 2³ = 8 |

The zero and negative laws are not arbitrary. Since 5³ ÷ 5³ must equal 1, and the subtraction law gives 5⁰, we need 5⁰ = 1. Similarly 2¹ ÷ 2⁴ = 2/16 = 1/8, and the law gives 2⁻³.

A **square root** of x is a number that, squared, gives x. Every positive number has two square roots, one positive and one negative, but the symbol √x always means the positive one. So √25 = 5, while the equation x² = 25 has two solutions, x = 5 and x = −5. Square roots of negative numbers are not real numbers.

Roots that are irrational, such as √2 or √50, are called **surds**. They can be simplified using √(ab) = √a × √b: √50 = √(25 × 2) = 5√2 and √72 = √(36 × 2) = 6√2. To remove a surd from a denominator, multiply top and bottom by it ("rationalising"): 6/√3 = 6√3/3 = 2√3.

## Scientific notation

Very large and very small numbers are awkward to write in full, so scientists use **scientific notation** (also called standard form): a number is written as `a × 10ⁿ`, where 1 ≤ a < 10 and n is an integer.

- 45,200,000 = 4.52 × 10⁷ (move the decimal point 7 places left).
- 0.000452 = 4.52 × 10⁻⁴ (move it 4 places right).

To multiply, multiply the front numbers and add the powers, then tidy up: (3 × 10⁵) × (4 × 10⁷) = 12 × 10¹² = 1.2 × 10¹³. To divide, divide the front numbers and subtract the powers: (6 × 10⁸) ÷ (1.5 × 10⁻³) = 4 × 10¹¹. To add or subtract, first rewrite both numbers with the same power of ten.

Scientific notation goes hand in hand with **significant figures**, the digits that carry real information. Writing 4.52 × 10⁷ says the value is known to three significant figures; writing 4.520 × 10⁷ claims four. Leading zeros in 0.000452 are only placeholders and are not significant.

## Worked examples

**Example 1: order of operations.** Evaluate 5 + 2 × (9 − 3)² ÷ 4 − 1.

1. Brackets: 9 − 3 = 6, giving 5 + 2 × 6² ÷ 4 − 1.
2. Powers: 6² = 36, giving 5 + 2 × 36 ÷ 4 − 1.
3. Multiplication and division, left to right: 2 × 36 = 72, then 72 ÷ 4 = 18, giving 5 + 18 − 1.
4. Addition and subtraction, left to right: 5 + 18 = 23, then 23 − 1 = 22.

The value is 22.

**Example 2: HCF and LCM in a real problem.** One bus leaves a station every 84 minutes and another every 90 minutes. Both leave at 6:00. When do they next leave together?

1. Factorise: 84 = 2² × 3 × 7 and 90 = 2 × 3² × 5.
2. The LCM takes every prime to its higher power: 2² × 3² × 5 × 7 = 4 × 9 × 35 = 1,260.
3. 1,260 minutes = 21 hours, so they next leave together at 3:00 the following morning.
4. Check: the HCF takes shared primes to the lower power, 2 × 3 = 6. Then HCF × LCM = 6 × 1,260 = 7,560, and 84 × 90 = 7,560, as the rule predicts.

**Example 3: scientific notation.** The average distance from the Earth to the Sun is about 1.496 × 10⁸ km, and light travels about 3.00 × 10⁵ km each second. Roughly how long does sunlight take to reach us?

1. Time = distance ÷ speed = (1.496 × 10⁸) ÷ (3.00 × 10⁵).
2. Divide the front numbers: 1.496 ÷ 3.00 ≈ 0.4987. Subtract the powers: 10⁸⁻⁵ = 10³.
3. So time ≈ 0.4987 × 10³ = 4.987 × 10² s, about 499 seconds.
4. In minutes: 499 ÷ 60 ≈ 8.3 minutes.

**Example 4: fractional and negative indices.** Evaluate 8^(2/3) × 4^(−1/2).

1. 8^(2/3) = (cube root of 8)² = 2² = 4.
2. 4^(−1/2) = 1/4^(1/2) = 1/2.
3. Product: 4 × 1/2 = 2.

## Common mistakes

- Doing multiplication before division (or addition before subtraction) instead of working left to right: 12 ÷ 4 × 3 is 9, not 1.
- Writing −3² = 9. Without brackets the power applies only to the 3, so −3² = −9.
- Calling 1 a prime number, or thinking all odd numbers are prime (9, 15 and 21 are not).
- Thinking a⁰ = 0. Any non-zero number to the power 0 is 1.
- Treating a negative index as a negative number: 2⁻³ is 1/8, not −8.
- Adding indices when the bases differ: 2³ × 3² is 72, not 6⁵.
- Writing √(a + b) = √a + √b. For example √(9 + 16) = √25 = 5, but √9 + √16 = 7.
- In scientific notation, leaving the front number outside 1 to 10, as in 12 × 10¹²; it should be 1.2 × 10¹³.

## Key terms

- **Natural number**: a counting number 1, 2, 3, ... (some texts include 0).
- **Integer**: a whole number, positive, negative or zero.
- **Rational number**: a number that can be written as p/q with p, q integers and q ≠ 0.
- **Irrational number**: a real number that cannot be written as a fraction; its decimal neither stops nor repeats.
- **Real number**: any number on the continuous number line, rational or irrational.
- **Place value**: the value a digit has because of its position in a number.
- **Prime number**: a natural number greater than 1 whose only factors are 1 and itself.
- **Prime factorisation**: writing a number as a product of primes, unique apart from order.
- **Highest common factor (HCF)**: the largest number that divides each of a set of numbers.
- **Lowest common multiple (LCM)**: the smallest positive number that is a multiple of each of a set of numbers.
- **Index (exponent)**: the small raised number showing how many times the base is multiplied.
- **Surd**: an irrational root such as √2, left in root form for exactness.
- **Scientific notation**: writing a number as a × 10ⁿ with 1 ≤ a < 10 and n an integer.

## Check yourself

1. Which of these are rational: 0.75, √9, √10, −8, 0.121212...?
Answer: 0.75 (= 3/4), √9 (= 3), −8 and 0.121212... (= 12/99 = 4/33) are rational; √10 is irrational.

2. Evaluate 20 − 12 ÷ 3 × 2 + 1.
Answer: 12 ÷ 3 = 4, then 4 × 2 = 8, so 20 − 8 + 1 = 13.

3. Write 1,764 as a product of primes and use it to find √1,764.
Answer: 1,764 = 2² × 3² × 7², so √1,764 = 2 × 3 × 7 = 42.

4. Find the HCF and LCM of 48 and 180.
Answer: 48 = 2⁴ × 3 and 180 = 2² × 3² × 5. HCF = 2² × 3 = 12; LCM = 2⁴ × 3² × 5 = 720 (check: 12 × 720 = 8,640 = 48 × 180).

5. Simplify 3⁵ × 3⁻² ÷ 3⁰ and give the value.
Answer: 3⁵⁻²⁻⁰ = 3³ = 27.

6. Write 0.0000067 and 52,000,000 in scientific notation, then find their product.
Answer: 6.7 × 10⁻⁶ and 5.2 × 10⁷; product = 34.84 × 10¹ = 3.484 × 10² = 348.4.

7. Convert the binary number 110101 to decimal.
Answer: 32 + 16 + 0 + 4 + 0 + 1 = 53.

8. Simplify √98 − √8.
Answer: √98 = 7√2 and √8 = 2√2, so the result is 5√2.

## Sources and further reading

- [Wikibooks](https://en.wikibooks.org): the open textbooks on arithmetic and on basic algebra cover place value, order of operations and the laws of indices with many practice problems.
- [ProofWiki](https://proofwiki.org): formal proofs of the Fundamental Theorem of Arithmetic, Euclid's theorem on the infinitude of primes and the irrationality of √2.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles on number systems, the order of operations, prime numbers and scientific notation, with history and further references.
- [MIT OpenCourseWare](https://ocw.mit.edu): introductory mathematics and number theory courses for readers who want to see how these ideas are developed at university level.
