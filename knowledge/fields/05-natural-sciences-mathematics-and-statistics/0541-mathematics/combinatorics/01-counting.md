---
title: Counting
subject: 0541/combinatorics
order: 1
levels: [3, 6]
sources: [proofwiki, wikipedia-en, wikibooks]
further_reading: [book-of-proof, mit-ocw]
---
# Counting

Combinatorics is the mathematics of counting without listing. How many passwords of a given form exist? How many ways can a committee be chosen? What is the chance that two people in a room share a birthday? These questions matter in probability, computer science (how long will an algorithm take, how many cases must it check), chemistry and cryptography. This lesson starts with the two basic rules of counting, builds up permutations, combinations and the binomial theorem, then adds three powerful ideas: the pigeonhole principle, inclusion-exclusion and recurrences. It ends with an outline of generating functions, a tool that turns counting problems into algebra.

## The sum and product rules

Almost every counting argument is built from two rules.

**The sum rule.** If a choice can be made from one group of `m` options or from a separate group of `n` options, with no option in both groups, there are `m + n` choices. A café offers 4 hot drinks and 3 cold drinks; you can order one drink in `4 + 3 = 7` ways.

**The product rule.** If a task is done in stages, with `m` options at the first stage and, whatever happened first, `n` options at the second, there are `m × n` ways to do the whole task. A meal of one of 4 drinks and one of 5 sandwiches can be chosen in `4 × 5 = 20` ways. The rule extends to any number of stages.

Some consequences:

- A string of length `k` over an alphabet of `n` symbols can be formed in `n^k` ways. There are `2^8 = 256` different bytes and `10^4 = 10,000` four-digit PINs.
- A set with `n` elements has `2^n` subsets, since each element is independently "in" or "out".

The key phrase in the product rule is "whatever happened first". The number of options at each stage must not depend on earlier choices, even if the options themselves do.

**Counting the complement.** Sometimes it is easier to count what you do not want. The number of 4-digit PINs with at least one repeated digit is all PINs minus those with four different digits: `10,000 - 10 × 9 × 8 × 7 = 10,000 - 5,040 = 4,960`.

## Permutations

A **permutation** is an arrangement of objects in order. The number of ways to arrange `n` different objects in a row is

`n! = n × (n - 1) × ... × 2 × 1`

("n factorial"), by the product rule: `n` choices for the first place, `n - 1` for the second, and so on. By convention `0! = 1`, because there is exactly one way to arrange nothing. Factorials grow fast: `5! = 120`, `10! = 3,628,800`, and `52!` (the number of orders of a pack of cards) has 68 digits.

If we only fill `k` places from `n` objects, the count is

`P(n, k) = n × (n - 1) × ... × (n - k + 1) = n! / (n - k)!`.

Gold, silver and bronze medals among 8 finalists can be awarded in `8 × 7 × 6 = 336` ways.

**Arrangements with repeated objects.** The letters of BANANA can be arranged in fewer than `6!` ways, because swapping the three As or the two Ns gives the same word. Divide out the repeats: `6! / (3! × 2!) = 720 / 12 = 60`. In general, `n` objects with `n1` of one kind, `n2` of another, and so on, can be arranged in `n! / (n1! n2! ...)` ways. MISSISSIPPI (1 M, 4 I, 4 S, 2 P) gives `11! / (4! 4! 2!) = 34,650`.

## Combinations

When order does not matter we count **combinations**. The number of ways to choose `k` objects from `n` is written `C(n, k)` or "n choose k":

`C(n, k) = n! / (k! (n - k)!)`.

Why? Choosing `k` objects in order can be done in `P(n, k)` ways. Each unordered selection appears `k!` times in that count, once for each ordering, so divide by `k!`. A 3-person committee from 10 people: `C(10, 3) = 720 / 6 = 120`. A poker hand of 5 cards from 52: `C(52, 5) = 2,598,960`.

Useful facts:

- **Symmetry:** `C(n, k) = C(n, n - k)`. Choosing who is on the committee is the same as choosing who is left out.
- **Pascal's rule:** `C(n, k) = C(n - 1, k - 1) + C(n - 1, k)`. Fix one person: either they are chosen (pick `k - 1` more from the other `n - 1`) or not (pick all `k` from the other `n - 1`).

Pascal's rule builds **Pascal's triangle**, in which each entry is the sum of the two above it:

```
          1
         1 1
        1 2 1
       1 3 3 1
      1 4 6 4 1
    1 5 10 10 5 1
```

Row `n` (counting the top as row 0) lists `C(n, 0), C(n, 1), ..., C(n, n)`. The triangle is named after Blaise Pascal's 17th-century treatise, but it was known centuries earlier to mathematicians in India, Persia and China.

**Stars and bars.** How many ways can 10 identical sweets be shared among 3 children (some may get none)? Write the sweets as 10 stars and separate the children's shares with 2 bars, as in `★★★|★★★★★|★★`. Every arrangement of 10 stars and 2 bars gives one sharing, so the answer is `C(12, 2) = 66`. In general, `k` identical items go into `n` boxes in `C(k + n - 1, n - 1)` ways.

## The binomial theorem

Expanding `(x + y)^n` means choosing, from each of the `n` brackets, either `x` or `y`. A term `x^k y^(n-k)` arises once for each way of choosing which `k` brackets supply an `x`, so its coefficient is `C(n, k)`. This is the **binomial theorem**:

`(x + y)^n = C(n, 0) y^n + C(n, 1) x y^(n-1) + ... + C(n, n) x^n`,

a sum of `C(n, k) x^k y^(n-k)` over `k = 0, 1, ..., n`. That is why the `C(n, k)` are also called **binomial coefficients**. For example,

`(x + y)^5 = x^5 + 5x^4y + 10x^3y^2 + 10x^2y^3 + 5xy^4 + y^5`,

using row 5 of Pascal's triangle.

Setting `x = y = 1` gives `C(n, 0) + C(n, 1) + ... + C(n, n) = 2^n`: the total number of subsets, counted by size. Setting `x = 1, y = -1` shows that the alternating sum `C(n, 0) - C(n, 1) + C(n, 2) - ...` is 0 for `n ≥ 1`, so a non-empty set has as many even-sized subsets as odd-sized ones. Proving an identity by showing both sides count the same thing is called a **combinatorial proof** (or double counting), and it is one of the most elegant techniques in the subject.

## The pigeonhole principle

**The pigeonhole principle:** if more than `n` objects are placed in `n` boxes, at least one box contains two or more objects. It sounds obvious, but it proves surprising things.

- Among any 13 people, two were born in the same month.
- In any group of 367 people, two share a birthday (allowing for 29 February).
- London has millions of people, but nobody has anywhere near a million hairs on their head. So at least two Londoners have exactly the same number of hairs (the boxes are the possible hair counts from 0 to 999,999).

**Generalised version:** if `N` objects go into `n` boxes, some box contains at least `⌈N/n⌉` objects, where `⌈ ⌉` means round up. With 100 students and 12 months, some month has at least `⌈100/12⌉ = 9` birthdays.

The principle only says that a crowded box exists; it does not say which one. That makes it a classic example of an existence proof.

*A geometric example.* Place 5 points in a square of side 2. Cut the square into four 1-by-1 squares. Two of the 5 points must lie in the same small square, and two points in a 1-by-1 square are at most its diagonal, `√2`, apart. So some two points are within `√2` of each other.

## Inclusion-exclusion

To count the elements in a union of overlapping sets, add the sizes and then correct for overlaps. For two sets:

`|A ∪ B| = |A| + |B| - |A ∩ B|`.

For three sets:

`|A ∪ B ∪ C| = |A| + |B| + |C| - |A ∩ B| - |A ∩ C| - |B ∩ C| + |A ∩ B ∩ C|`.

The pattern continues: add the single sets, subtract all pairwise intersections, add all triple intersections, and so on with alternating signs. An element in exactly `m` of the sets is counted `C(m, 1) - C(m, 2) + C(m, 3) - ... = 1` time in total, by the alternating-sum identity from the binomial theorem. So the formula counts every element exactly once.

**Derangements.** A **derangement** is a permutation that leaves nothing in its original place, as when `n` people each take a random coat from a cloakroom and nobody gets their own. Inclusion-exclusion on the sets "person `i` gets their own coat" gives the number of derangements:

`D(n) = n! × (1 - 1/1! + 1/2! - 1/3! + ... + (-1)^n / n!)`.

The first values are `D(1) = 0`, `D(2) = 1`, `D(3) = 2`, `D(4) = 9`, `D(5) = 44`. The bracket approaches `1/e ≈ 0.368` as `n` grows, so the chance that nobody gets their own coat settles at about 37%, whether there are 10 people or 10,000.

## Recurrences

Many counting problems are easiest to solve by relating the answer for size `n` to answers for smaller sizes. Such a relation is a **recurrence**.

**Tiling.** In how many ways `T(n)` can a 2-by-`n` strip be tiled with 1-by-2 dominoes? Look at the left end. Either one domino stands upright, leaving a 2-by-`(n - 1)` strip, or two dominoes lie flat, one above the other, leaving a 2-by-`(n - 2)` strip. So

`T(n) = T(n - 1) + T(n - 2)`, with `T(1) = 1` and `T(2) = 2`.

This gives 1, 2, 3, 5, 8, 13, ... the **Fibonacci numbers** `F(n)`, defined by `F(1) = F(2) = 1` and `F(n) = F(n - 1) + F(n - 2)`. In fact `T(n) = F(n + 1)`.

**Binary strings without "11".** Let `a(n)` count strings of 0s and 1s of length `n` with no two 1s next to each other. A valid string ends either in 0 (anything valid of length `n - 1`, then 0) or in 01 (anything valid of length `n - 2`, then 01). So `a(n) = a(n - 1) + a(n - 2)` again, with `a(1) = 2` and `a(2) = 3`, giving `a(n) = F(n + 2)`. For length 8 there are 55 such strings.

**Tower of Hanoi.** Moving `n` discs takes `H(n) = 2H(n - 1) + 1` moves (move `n - 1` discs aside, move the largest, move the `n - 1` back on top), with `H(1) = 1`. The solution is `H(n) = 2^n - 1`, which you can prove by induction.

Linear recurrences like Fibonacci's can be solved exactly. Trying `F(n) = r^n` gives `r^2 = r + 1`, with roots `φ = (1 + √5)/2 ≈ 1.618` (the golden ratio) and `ψ = (1 - √5)/2`. Fitting the starting values gives **Binet's formula** `F(n) = (φ^n - ψ^n) / √5`. Since `|ψ| < 1`, Fibonacci numbers grow roughly like `φ^n`.

## Generating functions in outline

A **generating function** packs a whole sequence `a0, a1, a2, ...` into one power series:

`A(x) = a0 + a1 x + a2 x^2 + a3 x^3 + ...`.

We treat `x` as a placeholder; the coefficient of `x^n` stores the answer for size `n`. The power comes from the fact that algebra on series matches operations on counting problems.

- **Products count combined choices.** To count ways to make an amount from coins of 1, 2 and 5 units, multiply `(1 + x + x^2 + ...)` (for 1-unit coins), `(1 + x^2 + x^4 + ...)` (for 2-unit coins) and `(1 + x^5 + x^10 + ...)` (for 5-unit coins). Picking a term from each factor picks how many of each coin, and the exponents add up to the total. Using the geometric series, the product is `1 / ((1 - x)(1 - x^2)(1 - x^5))`, and the coefficient of `x^10` is 10: there are 10 ways to make 10 units.
- **Recurrences become equations.** For the Fibonacci numbers, multiplying the recurrence by `x^n` and summing gives `F(x) = x / (1 - x - x^2)`. Expanding this fraction (by partial fractions) recovers Binet's formula.
- **The binomial theorem is a generating function:** `(1 + x)^n` generates the row `C(n, 0), C(n, 1), ...`.

Generating functions lead on to deeper results, such as formulas for the **Catalan numbers** 1, 1, 2, 5, 14, 42, ..., which count, among many other things, the ways to bracket a product and the ways to triangulate a polygon.

## Worked examples

**Example 1: a committee with conditions.** A club has 6 women and 4 men. How many 4-person committees contain exactly 2 women? How many contain at least one man?

1. Exactly 2 women: choose the women in `C(6, 2) = 15` ways and the 2 men in `C(4, 2) = 6` ways. Product rule: `15 × 6 = 90`.
2. At least one man: use the complement. All committees: `C(10, 4) = 210`. Committees with no men: `C(6, 4) = 15`.
3. Answer: `210 - 15 = 195`.

**Example 2: inclusion-exclusion with three sets.** How many integers from 1 to 1000 are divisible by 2, 3 or 5?

1. Single sets: `⌊1000/2⌋ = 500`, `⌊1000/3⌋ = 333`, `⌊1000/5⌋ = 200`. Sum 1033.
2. Pairs (divisible by 6, 10, 15): 166, 100, 66. Sum 332.
3. Triple (divisible by 30): 33.
4. Total: `1033 - 332 + 33 = 734`.

**Example 3: a binomial coefficient.** Find the coefficient of `x^3 y^2` in `(2x + y)^5`.

1. The general term is `C(5, k) (2x)^k y^(5-k)`. We need `k = 3`.
2. `C(5, 3) = 10` and `2^3 = 8`.
3. Coefficient: `10 × 8 = 80`.

**Example 4: the birthday problem.** In a group of 23 people, what is the probability that at least two share a birthday (ignore 29 February and assume all 365 days equally likely)?

1. Complement: the probability that all birthdays differ is `(365 × 364 × ... × 343) / 365^23`, with 23 factors on top.
2. This product is about 0.493.
3. So the probability of a shared birthday is about `1 - 0.493 = 0.507`, just over a half. Most people guess far lower, because they think of matching their own birthday rather than any pair; 23 people form `C(23, 2) = 253` pairs.

## Common mistakes

- Using permutations when order does not matter, or combinations when it does. Ask: would swapping two chosen items give a different outcome?
- Applying the sum rule to overlapping groups. If options can be in both groups, use inclusion-exclusion.
- Over-counting in "at least one" problems by choosing one special item first and then the rest freely; the same selection gets counted several times. Count the complement instead.
- Forgetting that `0! = 1` and `C(n, 0) = 1`.
- Using the product rule when the number of options at a stage depends on an earlier choice.
- Treating identical objects as distinct (or the reverse), for example in arranging the letters of a word with repeats.

## Key terms

- **Sum rule**: disjoint alternatives add.
- **Product rule**: independent stages multiply.
- **Factorial** `n!`: the product `1 × 2 × ... × n`, the number of orderings of `n` objects.
- **Permutation**: an ordered arrangement; `P(n, k) = n! / (n - k)!`.
- **Combination**: an unordered selection; `C(n, k) = n! / (k! (n - k)!)`.
- **Binomial theorem**: `(x + y)^n` is the sum of `C(n, k) x^k y^(n-k)`.
- **Pigeonhole principle**: more objects than boxes forces some box to hold at least two.
- **Inclusion-exclusion**: counting a union by adding and subtracting intersections with alternating signs.
- **Derangement**: a permutation with no element in its original position.
- **Recurrence**: an equation giving a term of a sequence from earlier terms.
- **Generating function**: a power series whose coefficients are the terms of a sequence.

## Check yourself

1. How many ways can 8 runners finish first, second and third?
Answer: `8 × 7 × 6 = 336`.

2. How many 5-card hands can be dealt from a 52-card pack?
Answer: `C(52, 5) = 2,598,960`.

3. How many different arrangements are there of the letters of BANANA?
Answer: `6! / (3! 2!) = 60`.

4. Write out `(x + 1)^4`.
Answer: `x^4 + 4x^3 + 6x^2 + 4x + 1`.

5. How many ways can 20 identical balls go into 3 distinct boxes?
Answer: `C(22, 2) = 231`.

6. A drawer holds 10 black and 10 white socks. How many must you take, in the dark, to be sure of a matching pair?
Answer: 3, by the pigeonhole principle with 2 colours as boxes.

7. How many permutations of 1, 2, 3, 4 leave no number in its own place?
Answer: `D(4) = 9`.

8. How many binary strings of length 6 have no two adjacent 1s?
Answer: `F(8) = 21`.

## Sources and further reading
- [Richard Hammack, Book of Proof](https://www.people.vcu.edu/~rhammack/BookOfProof/): the chapter on counting covers lists, factorials, combinations, Pascal's triangle and inclusion-exclusion (read online; link only).
- [MIT OpenCourseWare](https://ocw.mit.edu): the counting and generating-function lectures of 6.042J Mathematics for Computer Science.
- [ProofWiki](https://proofwiki.org): proofs of the binomial theorem, Pascal's rule, the inclusion-exclusion principle and the derangement formula.
- [English Wikipedia](https://en.wikipedia.org): articles "Pigeonhole principle", "Stars and bars (combinatorics)", "Birthday problem" and "Generating function".
- [Wikibooks](https://en.wikibooks.org): the book "Combinatorics" for more practice problems (check each chapter's quality).
