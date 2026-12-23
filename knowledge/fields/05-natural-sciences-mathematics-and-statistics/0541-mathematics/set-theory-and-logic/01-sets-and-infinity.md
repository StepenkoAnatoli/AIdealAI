---
title: Sets and infinity
subject: 0541/set-theory-and-logic
order: 1
levels: [6, 7]
sources: [proofwiki, wikipedia-en]
further_reading: [book-of-proof, nlab, mit-ocw]
---
# Sets and infinity

Almost all of modern mathematics can be written in the language of sets, and set theory is where mathematicians learned to reason precisely about infinity. In the late 19th century Georg Cantor showed that some infinite sets are bigger than others, a result that provoked fierce opposition. Paradoxes then forced mathematicians to write careful axioms for sets, and in 1931 Kurt Gödel proved that such axiom systems, if strong enough for arithmetic, have limits. This lesson covers sets and functions, countable and uncountable sets, Cantor's diagonal argument, the axioms of set theory in outline, and what Gödel's incompleteness theorems actually say, stated carefully because they are often misquoted.

## Sets and operations

A **set** is a collection of distinct objects, its **elements**; `x ∈ A` means "x is an element of A". A set is determined only by its elements: `{1, 2, 3}`, `{3, 1, 2}` and `{1, 1, 2, 3}` are the same set. Sets can be listed (`{2, 4, 6}`) or described by a property (`{n ∈ Z : n is even}`).

Standard sets: `N = {0, 1, 2, ...}` (some books start at 1), `Z`, `Q`, `R`, and the **empty set** `∅`.

`A` is a **subset** of `B`, written `A ⊆ B`, if every element of `A` is in `B`. The main operations:

| Operation | Notation | Elements |
|---|---|---|
| Union | `A ∪ B` | in `A` or `B` (or both) |
| Intersection | `A ∩ B` | in both |
| Difference | `A \ B` | in `A` but not `B` |
| Power set | `P(A)` | all subsets of `A` |
| Cartesian product | `A × B` | ordered pairs `(a, b)` with `a ∈ A`, `b ∈ B` |

A set with `n` elements has `2^n` subsets: `P({a, b}) = {∅, {a}, {b}, {a, b}}`. Note that `∅` (no elements) and `{∅}` (one element) differ.

## Functions

A **function** `f : A → B` assigns to each element `a` of the set `A` (the **domain**) exactly one element `f(a)` of `B` (the **codomain**). Formally, a function is a set of ordered pairs `(a, f(a))` with exactly one pair for each `a`, which shows how even functions can be built from sets.

Three properties matter most:

- **Injective** (one-to-one): different inputs give different outputs. If `f(a1) = f(a2)` then `a1 = a2`.
- **Surjective** (onto): every element of `B` is an output of some input.
- **Bijective**: both injective and surjective. A bijection pairs off the elements of `A` and `B` perfectly, and it has an **inverse function** `f⁻¹ : B → A`.

Examples, with `f : R → R`: `2x + 1` is a bijection (inverse `(y - 1)/2`); `x^2` is neither injective (`f(-2) = f(2)`) nor surjective (nothing maps to -1); `e^x` is injective but not surjective, never giving 0 or negatives. Domain and codomain matter: `x^2` from `[0, ∞)` to `[0, ∞)` is a bijection.

The **composition** `g ∘ f` means "do `f`, then `g`": `(g ∘ f)(x) = g(f(x))`. Compositions of bijections are bijections.

## Comparing sizes: countable sets

For finite sets, "same size" means "same number of elements". Cantor's insight was to use a definition that still works for infinite sets: **two sets have the same size (cardinality) if there is a bijection between them.** We write `|A| = |B|`. Matching chairs to people without counting either is the same idea.

Infinite sets then behave strangely. The even numbers are a proper part of `N`, yet `n ↦ 2n` is a bijection from `N` to them, so they are the same size. Only infinite sets can match a proper part of themselves.

A set is **countably infinite** if it has the same size as `N`, meaning its elements can be listed as `a0, a1, a2, ...` with every element appearing. **Countable** means finite or countably infinite. Examples:

- **`Z` is countable.** List it as `0, 1, -1, 2, -2, 3, -3, ...`.
- **`N × N` is countable.** Arrange the pairs in a grid and list them along diagonals: `(0,0)`, then `(1,0), (0,1)`, then `(2,0), (1,1), (0,2)`, and so on. The diagonal `a + b = s` contains `s + 1` pairs, which gives the explicit **Cantor pairing function** `π(a, b) = (a + b)(a + b + 1)/2 + b`, a bijection from `N × N` to `N`.
- **`Q` is countable.** Each positive rational is `p/q` in lowest terms, so it corresponds to the pair `(p, q)`. Listing pairs diagonally and skipping repeats like `2/4` lists every positive rational; then interleave the negatives as for `Z`. So although rationals are "dense" (between any two there is another), there are no more of them than natural numbers.
- **Algebraic numbers** (roots of polynomials with integer coefficients, such as `√2`) are countable: there are countably many such polynomials, each with finitely many roots.

**Hilbert's hotel**, from David Hilbert's lectures in the 1920s, dramatises this: a full hotel with infinitely many rooms can take a new guest by moving each guest from room `n` to room `n + 1`, and infinitely many new guests by moving each from room `n` to room `2n`, freeing the odd rooms.

## Uncountable sets and Cantor's diagonal argument

Is every infinite set countable? Cantor showed in 1874 that the answer is no, and in 1891 he gave the famous **diagonal argument**.

**Theorem.** The real numbers between 0 and 1 are uncountable.

*Proof.* Suppose, for contradiction, that they could all be listed as `r1, r2, r3, ...`. Write each in decimal:

```
r1 = 0.5 1 0 5 1 1 ...
r2 = 0.4 1 3 2 0 4 ...
r3 = 0.8 2 4 5 0 2 ...
r4 = 0.2 3 3 0 1 2 ...
...
```

Build a new number `d = 0.d1 d2 d3 ...` by looking at the diagonal: let `dn = 5` if the `n`-th digit of `rn` is not 5, and `dn = 6` if it is 5. In the list above the diagonal digits are 5, 1, 4, 0, so `d = 0.6555...`. Then `d` differs from `r1` in the 1st digit, from `r2` in the 2nd, and in general from `rn` in the `n`-th digit. So `d` is not in the list, contradicting the assumption that every real in `(0, 1)` was listed. ∎

A subtle point: some numbers have two decimal forms, such as `0.1999... = 0.2000...`. Using only digits 5 and 6 avoids this, since `d` then has only one decimal form.

So `R` is uncountable too; in fact `(0, 1)` and `R` have the same size (see the worked examples), the cardinality of the **continuum**. Since the algebraic numbers are countable, "almost all" reals are **transcendental** (not algebraic), though proving that a particular number such as `π` is transcendental is hard.

**Cantor's theorem** generalises the diagonal idea: **for any set `A`, the power set `P(A)` is strictly larger than `A`.** There is no surjection `f : A → P(A)`, because the set `D = {x ∈ A : x ∉ f(x)}` cannot equal `f(a)` for any `a`: if it did, then `a ∈ D` exactly when `a ∉ D`. Applying the theorem again and again gives an endless ladder of ever larger infinities: `|N| < |P(N)| < |P(P(N))| < ...`.

**The continuum hypothesis**, proposed by Cantor, says there is no set whose size is strictly between `|N|` and `|R|`. Gödel showed in 1940 that it cannot be disproved from the standard axioms (if those axioms are consistent), and Paul Cohen showed in 1963 that it cannot be proved from them either. It is **independent** of the standard axioms.

## Paradoxes and the axioms of set theory

Early set theory allowed a set to be formed from any property. In 1901 Bertrand Russell found the flaw. Suppose `R = {x : x ∉ x}`, the sets that are not members of themselves, is a set. If `R ∈ R`, then by definition `R ∉ R`; if `R ∉ R`, then `R ∈ R`. **Russell's paradox** shows that "every property defines a set" cannot be a rule of mathematics.

The response was axioms saying which sets exist. The standard system is **ZFC**, after Ernst Zermelo (whose first axiom system appeared in 1908), Abraham Fraenkel and the axiom of Choice. In outline:

- **Extensionality**: sets with the same elements are equal.
- **Empty set** and **pairing**: `∅` exists, and for any `a`, `b`, the set `{a, b}` exists.
- **Union**: the union of the members of a set is a set.
- **Power set**: the set of all subsets of a set exists.
- **Separation**: from an existing set `A` you may carve out `{x ∈ A : P(x)}` for a property `P`. This is the repair for Russell's paradox: you can only select from a set you already have.
- **Replacement**: the image of a set under a definable function is a set.
- **Infinity**: there is an infinite set (one containing `∅` and closed under `x ↦ x ∪ {x}`, which builds the natural numbers `0 = ∅`, `1 = {0}`, `2 = {0, 1}`, ...).
- **Foundation** (regularity): no set is an endlessly descending chain of members; in particular no set is a member of itself.
- **Choice**: from any collection of non-empty sets one can choose one element from each.

Almost all ordinary mathematics can be built inside ZFC. The **axiom of choice** is the most debated: many standard results need it ("every vector space has a basis"), but it also implies the Banach-Tarski paradox: a solid ball can be cut into finitely many pieces (too wild to have a volume) and reassembled into two balls the same size as the original. Gödel and Cohen showed that choice, too, is independent of the other axioms.

## Gödel's incompleteness theorems, stated carefully

Around 1920 David Hilbert hoped to base mathematics on axioms that could be shown, by safe finite reasoning, to be consistent and complete. Gödel's 1931 work showed that this cannot be done.

First, some vocabulary. A **formal system** (or theory) `T` has a precise language, axioms and rules of proof, so that checking whether something is a proof is purely mechanical. `T` is **consistent** if it never proves both a statement and its negation. `T` is **complete** if for every statement `S` in its language, it proves `S` or proves `not S`. `T` is **effectively axiomatised** if there is an algorithm that can decide whether a given statement is one of its axioms (finite lists of axioms qualify, and so do ZFC and Peano arithmetic).

**First incompleteness theorem.** Let `T` be a consistent, effectively axiomatised formal system that can express and prove a certain basic amount of arithmetic of the natural numbers. Then `T` is incomplete: there is a statement in the language of `T` that `T` can neither prove nor disprove.

(Gödel's original proof needed a slightly stronger assumption than consistency, called ω-consistency; J. Barkley Rosser removed that need in 1936.)

The idea: Gödel coded statements and proofs as numbers, so that statements about arithmetic can talk indirectly about provability in `T`. He then built a sentence `G` which, read through the code, says "`G` is not provable in `T`". If `T` proved `G`, it would prove something false about itself; so if `T` is consistent, `T` does not prove `G`, and therefore what `G` says is true. Thus `G` is a true statement about the natural numbers that `T` cannot prove.

**Second incompleteness theorem.** If `T` is consistent, effectively axiomatised and contains enough arithmetic (Peano arithmetic is enough), then `T` cannot prove the statement, written in its own language, that expresses "`T` is consistent".

What the theorems do **not** say:

- They do not say mathematics is inconsistent, or that truth is relative or a matter of opinion.
- They do not say some statements can never be proved by any means. A statement unprovable in `T` may be provable in a stronger system, which then has unprovable statements of its own.
- They apply only to systems meeting all the conditions. Some theories are complete because they cannot express enough arithmetic; Alfred Tarski showed that the first-order theory of the real numbers as an ordered field is complete.
- They are different from Gödel's **completeness theorem** (1929), which is about first-order logic itself: every statement true in all models of a set of axioms can be proved from them.

Natural examples exist: **Goodstein's theorem**, about sequences that grow enormously before reaching 0, is true but was shown by Laurie Kirby and Jeff Paris in 1982 to be unprovable in Peano arithmetic. Alan Turing's 1936 proof that no algorithm decides whether every program halts (the **halting problem**) is closely related and uses a diagonal argument like Cantor's.

## Worked examples

**Example 1: Cantor pairing.** Using `π(a, b) = (a + b)(a + b + 1)/2 + b`, find the number assigned to `(2, 3)`, and find the pair assigned to 12.

1. `a + b = 5`, so `π(2, 3) = 5 × 6 / 2 + 3 = 15 + 3 = 18`.
2. For 12: find the largest `s` with `s(s + 1)/2 ≤ 12`. `s = 4` gives 10; `s = 5` gives 15, too big. So `s = 4`.
3. Then `b = 12 - 10 = 2` and `a = s - b = 2`. The pair is `(2, 2)`. Check: `4 × 5 / 2 + 2 = 12`.

**Example 2: an explicit bijection from `N` to `Z`.** Define `f(n) = n/2` if `n` is even and `f(n) = -(n + 1)/2` if `n` is odd.

1. Values: `f(0) = 0`, `f(1) = -1`, `f(2) = 1`, `f(3) = -2`, `f(4) = 2`, ...
2. Injective: even inputs give the non-negative integers, each once; odd inputs give the negative integers, each once; the two ranges do not overlap.
3. Surjective: any `m ≥ 0` is `f(2m)`, and any `m < 0` is `f(-2m - 1)`.
4. So `f` is a bijection, and `|N| = |Z|`.

**Example 3: `(0, 1)` and `R` have the same size.**

1. Let `g(x) = (2x - 1) / (x(1 - x))` on `(0, 1)`. It is continuous, tends to minus infinity as `x` approaches 0 and to plus infinity as `x` approaches 1.
2. Its derivative is `(2x^2 - 2x + 1) / (x^2 (1 - x)^2)`, and the top equals `x^2 + (1 - x)^2 > 0`, so `g` is strictly increasing.
3. So `g` takes every real value exactly once: a bijection from `(0, 1)` to `R`. (`tan(π(x - 1/2))` also works.)

## Common mistakes

- Thinking all infinite sets are the same size, or that a proper subset of an infinite set must be smaller.
- Believing the rationals are uncountable because they are dense.
- Concluding from the diagonal argument that "the list just missed one number, so add it". The argument applies to every list, including the new one.
- Saying Gödel proved "some truths can never be known" or "mathematics is inconsistent". The theorems concern particular formal systems and their own proofs.
- Forgetting the conditions of the incompleteness theorems: consistency, an effective set of axioms, and enough arithmetic.
- Confusing Gödel's completeness theorem with the incompleteness theorems.

## Key terms

- **Set**: a collection of distinct elements.
- **Injective / surjective / bijective**: one-to-one / onto / both.
- **Cardinality**: the size of a set; two sets have equal cardinality when a bijection exists between them.
- **Countable**: finite, or in bijection with `N`.
- **Uncountable**: infinite but not countable, such as `R`.
- **Diagonal argument**: Cantor's method of building an object that differs from every item in a list.
- **Cantor's theorem**: every set is strictly smaller than its power set.
- **Continuum hypothesis**: no cardinality lies strictly between those of `N` and `R`; independent of ZFC.
- **ZFC**: Zermelo-Fraenkel set theory with the axiom of choice, the standard foundation of mathematics.
- **Incompleteness theorems**: Gödel's 1931 results on the limits of consistent, effectively axiomatised systems that contain arithmetic.

## Check yourself

1. Is `f : Z → Z`, `f(n) = n + 5`, a bijection?
Answer: Yes; its inverse is `n ↦ n - 5`.

2. How many elements does `P(P(∅))` have?
Answer: `P(∅) = {∅}` has 1 element, so `P(P(∅)) = {∅, {∅}}` has 2.

3. Give a bijection between `N` and the odd natural numbers.
Answer: `n ↦ 2n + 1`.

4. In the diagonal argument, why must the new number `d` differ from every number in the list?
Answer: It is built to differ from the `n`-th number in the `n`-th decimal digit, and its digits (only 5 and 6) give it a single decimal form.

5. What does Russell's paradox show, and how does ZFC avoid it?
Answer: Not every property defines a set. ZFC's separation axiom only allows forming subsets of sets that already exist, so `{x : x ∉ x}` is never formed.

6. True or false: Gödel's first theorem shows that Peano arithmetic, if consistent, leaves some arithmetical statement neither proved nor disproved.
Answer: True; Peano arithmetic is effectively axiomatised and contains enough arithmetic.

7. Does the second incompleteness theorem mean we cannot know whether ZFC is consistent?
Answer: It means ZFC cannot prove its own consistency if it is consistent. Its consistency can be proved in stronger systems, but those rely on stronger assumptions, so the theorem limits absolute, self-contained certainty rather than all knowledge.

## Sources and further reading
- [Richard Hammack, Book of Proof](https://www.people.vcu.edu/~rhammack/BookOfProof/): chapters on sets, functions and cardinality, including countable and uncountable sets (read online; link only).
- [ProofWiki](https://proofwiki.org): proofs of Cantor's theorem, the countability of the rationals, the uncountability of the reals and Russell's paradox.
- [nLab](https://ncatlab.org): pages on ZFC and on Gödel's incompleteness theorem for a more advanced view (link only).
- [MIT OpenCourseWare](https://ocw.mit.edu): the infinite sets lectures in 6.042J Mathematics for Computer Science.
- [English Wikipedia](https://en.wikipedia.org): articles "Cantor's diagonal argument", "Zermelo-Fraenkel set theory", "Continuum hypothesis" and "Gödel's incompleteness theorems".
