---
title: Logic and proof
subject: 0541/proof-and-discrete-maths
order: 1
levels: [6]
sources: [proofwiki, wikipedia-en]
further_reading: [book-of-proof, mit-ocw]
---
# Logic and proof

At school, mathematics often feels like calculating. At university it becomes mostly about proving: showing, by careful reasoning, that a statement must be true in every case, not just in the examples tried. This lesson gives you the tools for that. It covers the logic of statements and quantifiers, the language of sets, the main proof methods (direct proof, contrapositive, contradiction and induction), the basics of counting, and an introduction to graphs. These topics form discrete mathematics, the mathematics of separate, countable objects, which is also the mathematical foundation of computer science.

## Statements and logical connectives

A **proposition** (or statement) is a sentence that is either true or false. "7 is prime" is a true proposition; "4 is odd" is a false one. "Close the door" and "x > 3" (with no value of `x` given) are not propositions.

We build compound statements from simpler ones `P` and `Q` with **connectives**:

| Symbol | Name | Read as | True when |
|---|---|---|---|
| `¬P` | negation | not P | P is false |
| `P ∧ Q` | conjunction | P and Q | both are true |
| `P ∨ Q` | disjunction | P or Q | at least one is true |
| `P → Q` | implication | if P then Q | except when P is true and Q false |
| `P ↔ Q` | biconditional | P if and only if Q | P and Q have the same truth value |

Note that mathematical "or" is inclusive: "P or Q" is true when both are true.

The implication `P → Q` surprises many people. Its truth table:

| P | Q | P → Q |
|---|---|---|
| T | T | T |
| T | F | F |
| F | T | T |
| F | F | T |

An implication is a promise: "if P, then Q". The promise is broken only when P happens and Q does not. If P is false, the promise has not been broken, so the implication counts as true (we say it is "vacuously true").

From an implication `P → Q` we can form three related statements:

- **Converse**: `Q → P`
- **Inverse**: `¬P → ¬Q`
- **Contrapositive**: `¬Q → ¬P`

The contrapositive is always logically equivalent to the original; the converse is not. "If a number is divisible by 4, it is even" is true. Its contrapositive, "if a number is not even, it is not divisible by 4", is also true. Its converse, "if a number is even, it is divisible by 4", is false (6 is a counterexample).

**De Morgan's laws** tell you how to negate "and" and "or":

- `¬(P ∧ Q)` is equivalent to `¬P ∨ ¬Q`
- `¬(P ∨ Q)` is equivalent to `¬P ∧ ¬Q`

And the negation of an implication: `¬(P → Q)` is equivalent to `P ∧ ¬Q`. To show "if P then Q" is false, you need one case where P holds and Q fails.

## Quantifiers

Statements about many objects use **quantifiers**:

- `∀x` "for all x" (the universal quantifier)
- `∃x` "there exists an x" (the existential quantifier)

"Every real number squared is non-negative" is `∀x ∈ R, x^2 ≥ 0`. "Some integer is even and prime" is `∃n ∈ Z, n is even and n is prime` (true: `n = 2`).

Negating flips the quantifier and negates what follows:

- `¬(∀x, P(x))` is equivalent to `∃x, ¬P(x)`
- `¬(∃x, P(x))` is equivalent to `∀x, ¬P(x)`

So to disprove "all swans are white" you need just one non-white swan: a **counterexample**. But to prove "all" statements, examples are never enough; you need an argument that covers every case.

Quantifier order matters: "everyone trusts someone" (`∀x ∃y`) differs from "someone is trusted by everyone" (`∃y ∀x`).

## Sets

A **set** is a collection of distinct objects, its **elements**. We write `x ∈ A` for "x is an element of A". Sets can be listed, `{1, 2, 3}`, or described by a rule, `{x ∈ Z : x > 0}` ("integers x such that x > 0"). Standard sets: `N` natural numbers, `Z` integers, `Q` rationals, `R` reals, and `∅`, the empty set.

Operations on sets `A` and `B` inside a universal set `U`:

| Operation | Symbol | Elements |
|---|---|---|
| Union | `A ∪ B` | in A or B (or both) |
| Intersection | `A ∩ B` | in both A and B |
| Difference | `A \ B` | in A but not B |
| Complement | `A^c` | in U but not in A |
| Cartesian product | `A × B` | all ordered pairs `(a, b)` with `a ∈ A`, `b ∈ B` |

`A` is a **subset** of `B`, written `A ⊆ B`, if every element of A is in B. Two sets are equal when each is a subset of the other, and that is exactly how equality of sets is usually proved. The **power set** of A is the set of all its subsets; if A has `n` elements, its power set has `2^n`, because each element is either in or out of a subset.

The connectives and set operations mirror each other: union matches "or", intersection matches "and", complement matches "not". De Morgan's laws hold for sets too: `(A ∪ B)^c = A^c ∩ B^c`.

## Direct proof and proof by contrapositive

A **proof** is a chain of statements, each following from definitions, earlier results or previous lines, that ends with the claim. Good proofs start from precise definitions. For example:

- An integer `n` is **even** if `n = 2k` for some integer `k`, and **odd** if `n = 2k + 1` for some integer `k`.
- An integer `a` **divides** `b` (written `a | b`) if `b = ak` for some integer `k`.

**Direct proof.** To prove `P → Q`, assume `P` and deduce `Q`.

*Claim: the sum of two odd integers is even.* Proof: let the odd integers be `m = 2a + 1` and `n = 2b + 1` for integers `a, b`. Then `m + n = 2a + 2b + 2 = 2(a + b + 1)`. Since `a + b + 1` is an integer, `m + n` is even. ∎

Using letters rather than particular numbers makes the argument cover every case. The symbol ∎ marks the end of a proof.

**Proof by contrapositive.** Since `P → Q` is equivalent to `¬Q → ¬P`, sometimes it is easier to prove the latter.

*Claim: if `n^2` is even, then `n` is even.* A direct approach is awkward (what do we do with `n^2 = 2k`?). The contrapositive is: if `n` is odd, then `n^2` is odd. Proof: write `n = 2k + 1`. Then `n^2 = 4k^2 + 4k + 1 = 2(2k^2 + 2k) + 1`, which is odd. ∎

## Proof by contradiction

To prove a statement `S` by **contradiction**, assume `S` is false and deduce something impossible, such as `1 = 0` or "an integer is both even and odd". Since a true starting point cannot lead to a contradiction, the assumption must be wrong, so `S` is true.

*Claim: √2 is irrational.* Proof: suppose instead that `√2 = p/q` where `p` and `q` are integers with no common factor (any fraction can be reduced to such lowest terms). Squaring gives `p^2 = 2q^2`, so `p^2` is even, and by the previous result `p` is even, say `p = 2r`. Then `4r^2 = 2q^2`, so `q^2 = 2r^2` is even, and `q` is even. Now `p` and `q` are both even, so they share the factor 2, contradicting lowest terms. Therefore √2 is irrational. ∎

*Claim: there are infinitely many prime numbers.* This argument appears in Euclid's *Elements*, written around 300 BC. Proof: suppose there were only finitely many primes, `p_1, p_2, ..., p_k`. Consider `N = p_1 p_2 ... p_k + 1`. Every integer greater than 1 has at least one prime factor, so some `p_i` divides `N`. But `p_i` also divides the product `p_1 ... p_k`, so it divides their difference, which is 1. No prime divides 1. Contradiction, so there are infinitely many primes. ∎ (Note that `N` itself need not be prime; for the first six primes, `2·3·5·7·11·13 + 1 = 30031 = 59 × 509`. The proof only needs `N` to have a prime factor not in the list.)

## Proof by induction

**Mathematical induction** proves statements of the form "for every integer `n ≥ 1`, `P(n)` is true". It works like a line of dominoes:

1. **Base case:** show `P(1)` is true (the first domino falls).
2. **Inductive step:** show that for every `k ≥ 1`, if `P(k)` is true then `P(k + 1)` is true (each domino knocks over the next).

Then `P(n)` holds for all `n ≥ 1`. The assumption "`P(k)` is true" in step 2 is called the **inductive hypothesis**. The base case can start at any integer, such as `n = 0` or `n = 5`.

*Claim: `1 + 2 + ... + n = n(n + 1)/2` for all `n ≥ 1`.*

- Base case: `n = 1`. Left side 1; right side `1 × 2 / 2 = 1`. True.
- Inductive step: assume `1 + ... + k = k(k + 1)/2`. Then
  `1 + ... + k + (k + 1) = k(k + 1)/2 + (k + 1) = (k + 1)(k/2 + 1) = (k + 1)(k + 2)/2`,
  which is the formula with `n = k + 1`. ∎

**Strong induction** lets the inductive step assume `P(1), ..., P(k)` all hold, not just `P(k)`. It is useful for results like "every integer greater than 1 is a product of primes", where `k + 1` splits into two smaller factors that need not be `k`.

Induction is closely tied to recursion in computer science.

## Counting

**Combinatorics** is the art of counting without listing. The core principles:

- **Addition principle:** if a task can be done in one of `m` ways or one of `n` different ways (with no overlap), there are `m + n` ways.
- **Multiplication principle:** if a task has a first step with `m` options and then a second with `n` options, there are `m × n` ways in total. A number plate of 3 letters then 3 digits allows `26^3 × 10^3 = 17,576,000` plates.
- **Permutations:** the number of ordered arrangements of `k` items chosen from `n` is `n!/(n - k)!`, where `n! = n × (n - 1) × ... × 1` and `0! = 1`. Gold, silver and bronze among 10 runners: `10 × 9 × 8 = 720` ways. All 5 books on a shelf: `5! = 120`.
- **Combinations:** when order does not matter, the number of ways to choose `k` from `n` is `C(n, k) = n! / (k! (n - k)!)`, read "n choose k". A committee of 3 from 10 people: `C(10, 3) = 120`. Five-card poker hands from 52 cards: `C(52, 5) = 2,598,960`.
- **Inclusion-exclusion:** `|A ∪ B| = |A| + |B| - |A ∩ B|`. Add the two sets, then subtract what was counted twice.
- **Complement counting:** sometimes it is easier to count what you do not want. Four-digit PIN codes with at least one repeated digit: all codes minus codes with all digits different, `10^4 - 10 × 9 × 8 × 7 = 10,000 - 5040 = 4960`.
- **Pigeonhole principle:** if more than `n` objects go into `n` boxes, some box holds at least two. So among any 13 people, two share a birth month.

## Graphs

A **graph** is a set of **vertices** (points) joined by **edges** (lines). Graphs model road maps, social networks, the internet, molecules and task schedules. The subject is usually said to begin with Leonhard Euler's 1736 solution of the Königsberg bridges puzzle, which asked whether one could walk across each of the city's seven bridges exactly once.

Basic vocabulary:

- The **degree** of a vertex is the number of edges touching it.
- A **path** is a sequence of vertices joined by edges; a **cycle** is a path that returns to its start without repeating edges or other vertices.
- A graph is **connected** if there is a path between every pair of vertices.
- A **tree** is a connected graph with no cycles. A tree with `n` vertices always has exactly `n - 1` edges.
- The **complete graph** `K_n` has an edge between every pair of its `n` vertices, so it has `C(n, 2) = n(n - 1)/2` edges.
- In a **directed graph** edges have arrows; in a **weighted graph** they carry numbers such as distances.

Two fundamental results:

- **Handshake lemma:** the sum of all vertex degrees equals twice the number of edges, because each edge has two ends. Consequently, every graph has an even number of vertices of odd degree.
- **Euler's theorem on trails:** a connected graph has a walk using every edge exactly once (an **Euler trail**) if and only if it has 0 or 2 vertices of odd degree. In Königsberg all four land areas had odd degree, so the walk was impossible.

Graph algorithms, such as shortest-path search in route planners, are central in computer science, and in AI knowledge graphs store facts as vertices and labelled edges.

## Worked examples

**Example 1: induction.** Prove that `1 + 3 + 5 + ... + (2n - 1) = n^2` for all `n ≥ 1`.

1. Base case `n = 1`: the left side is 1 and `1^2 = 1`. True.
2. Inductive hypothesis: assume `1 + 3 + ... + (2k - 1) = k^2`.
3. Next term: the `(k + 1)`-th odd number is `2(k + 1) - 1 = 2k + 1`.
4. Then `1 + ... + (2k - 1) + (2k + 1) = k^2 + 2k + 1 = (k + 1)^2`.
5. So the statement holds for `k + 1`, and by induction for every `n ≥ 1`. ∎

**Example 2: inclusion-exclusion.** How many integers from 1 to 100 are divisible by 2 or by 3?

1. Divisible by 2: `⌊100/2⌋ = 50`.
2. Divisible by 3: `⌊100/3⌋ = 33`.
3. Divisible by both, which means by 6: `⌊100/6⌋ = 16`.
4. Total: `50 + 33 - 16 = 67`.

**Example 3: handshakes.** At a meeting of 6 people, everyone shakes hands with everyone else once. How many handshakes? Could there be a group of 7 where each person shakes exactly 3 hands?

1. People are vertices of `K_6`; handshakes are edges: `C(6, 2) = 15`.
2. For the second question, the sum of degrees would be `7 × 3 = 21`. By the handshake lemma that sum must be even (twice the number of edges). 21 is odd, so it is impossible.

## Common mistakes

- Proving a "for all" statement by checking examples. Examples can disprove but never prove a universal claim.
- Confusing an implication with its converse. "If P then Q" does not mean "if Q then P".
- In induction, assuming what you are trying to prove (assuming `P(n)` for all `n`) instead of only `P(k)` for a fixed `k`.
- Skipping the base case. Without it, the dominoes never start falling.
- Negating "for all x, P(x)" as "for all x, not P(x)". The correct negation is "there exists x with not P(x)".
- Using combinations when order matters, or permutations when it does not.
- Double counting in "or" problems; remember to subtract the overlap.

## Key terms

- **Proposition**: a statement that is either true or false.
- **Implication**: `P → Q`, false only when P is true and Q is false.
- **Contrapositive**: `¬Q → ¬P`, logically equivalent to `P → Q`.
- **Quantifier**: "for all" (∀) or "there exists" (∃).
- **Counterexample**: a single case showing a universal statement is false.
- **Set**: a collection of distinct elements.
- **Proof by contradiction**: assuming a statement is false and deriving an impossibility.
- **Mathematical induction**: proving a base case and that each case implies the next.
- **Combination**: a selection where order does not matter, counted by `C(n, k)`.
- **Pigeonhole principle**: more objects than boxes forces some box to hold two.
- **Graph**: vertices joined by edges.
- **Degree**: the number of edges at a vertex.
- **Tree**: a connected graph without cycles.

## Check yourself

1. Write the contrapositive and the converse of "if it is raining, the ground is wet". Which is equivalent to the original?
Answer: Contrapositive: "if the ground is not wet, it is not raining" (equivalent). Converse: "if the ground is wet, it is raining" (not equivalent; a sprinkler could wet it).

2. Negate: "every student passed at least one exam".
Answer: "Some student passed no exams."

3. If `A = {1, 2, 3, 4}` and `B = {3, 4, 5}`, find `A ∪ B`, `A ∩ B` and `A \ B`.
Answer: `{1, 2, 3, 4, 5}`, `{3, 4}` and `{1, 2}`.

4. Prove that the product of two odd integers is odd.
Answer: `(2a + 1)(2b + 1) = 4ab + 2a + 2b + 1 = 2(2ab + a + b) + 1`, which is odd.

5. In how many ways can you choose 3 toppings from 8?
Answer: `C(8, 3) = 56`.

6. How many integers from 1 to 1000 are divisible by 3 or 5?
Answer: `333 + 200 - 66 = 467`.

7. A tree has 20 vertices. How many edges does it have, and what is the sum of its degrees?
Answer: 19 edges, so the degrees add up to 38.

## Sources and further reading
- [Richard Hammack, Book of Proof](https://www.people.vcu.edu/~rhammack/BookOfProof/): a free introduction to sets, logic, counting, and direct, contrapositive, contradiction and induction proofs (read online; link only).
- [ProofWiki](https://proofwiki.org): proofs of the irrationality of √2, Euclid's theorem on primes, the handshake lemma and De Morgan's laws.
- [MIT OpenCourseWare](https://ocw.mit.edu): the course 6.042J Mathematics for Computer Science, covering proofs, induction, counting and graph theory.
- [English Wikipedia](https://en.wikipedia.org): articles "Mathematical induction", "Pigeonhole principle", "Seven Bridges of Königsberg" and "Graph theory".
