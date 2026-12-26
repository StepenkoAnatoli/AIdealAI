---
title: Topology
subject: 0541/topology
order: 1
levels: [7]
sources: [wikipedia-en, proofwiki]
further_reading: [nlab, mit-ocw]
---
# Topology

Topology is sometimes called "rubber-sheet geometry". It studies the properties of shapes that survive stretching, bending and squeezing, but not tearing or gluing. To a topologist, a coffee mug and a doughnut are the same shape, because each has exactly one hole, while a sphere and a doughnut are different, because no amount of stretching will put a hole through a sphere. Behind the jokes is a precise theory that underpins modern analysis, geometry and physics. This lesson builds it from the ground up: open sets and topological spaces, continuity, homeomorphisms, connectedness, compactness, the Euler characteristic, and the idea of a manifold.

## Open sets: from distance to topology

Start on the real line. An **open interval** `(a, b)` contains every point strictly between `a` and `b` but not the ends. Its key feature: around every point inside, there is a little room to wiggle. If `x` is in `(0, 1)`, then some small interval `(x - ε, x + ε)` lies entirely inside. The closed interval `[0, 1]` lacks this at its ends: every interval around 0 pokes out to the left.

This generalises to any space with a notion of distance, a **metric space**. The **open ball** of radius `r` about `x` is the set of points at distance less than `r` from `x`. A set `U` is **open** if every point of `U` has some open ball around it lying inside `U`. A set is **closed** if its complement is open.

| Set in `R` | Open? | Closed? |
|---|---|---|
| `(0, 1)` | yes | no |
| `[0, 1]` | no | yes |
| `[0, 1)` | no | no |
| `R` and the empty set | yes | yes |

Open sets in a metric space obey three rules: the empty set and the whole space are open; any union of open sets (even infinitely many) is open; and the intersection of finitely many open sets is open. (Infinite intersections can fail: the intervals `(-1/n, 1/n)` for `n = 1, 2, 3, ...` are all open, but their intersection is the single point `{0}`, which is not.)

The big leap of topology, made in the early twentieth century, was to turn those three rules into a definition and forget distance altogether. A **topology** on a set `X` is a collection `T` of subsets of `X`, called the open sets, such that:

1. The empty set and `X` are in `T`.
2. Any union of sets in `T` is in `T`.
3. Any finite intersection of sets in `T` is in `T`.

The pair `(X, T)` is a **topological space**. Distances, angles and straightness are gone; what remains is a notion of "nearness" encoded by which sets are open.

## Continuity

In calculus, a function is continuous if small changes in input produce small changes in output: for every `ε > 0` there is a `δ > 0` such that `|x - a| < δ` implies `|f(x) - f(a)| < ε`. Translated into open sets, this becomes strikingly simple:

**A function `f : X → Y` is continuous if and only if, for every open set `V` in `Y`, the preimage `f^(-1)(V) = {x : f(x) in V}` is open in `X`.**

For metric spaces this is a theorem equivalent to the ε-δ definition; for general topological spaces it is the definition. Note that it uses preimages, not images. A continuous function can send an open set to a non-open one: the constant function `f(x) = 0` sends the open set `R` to the single point `{0}`.

For example, take `f(x) = x^2` and the open set `V = (1, 4)`. The preimage is all `x` with `1 < x^2 < 4`, which is `(-2, -1) ∪ (1, 2)`, a union of open intervals and therefore open, as continuity requires.

## Homeomorphism: when are two shapes the same?

A **homeomorphism** is a continuous bijection whose inverse is also continuous. Two spaces are **homeomorphic** if there is a homeomorphism between them; topologically they are indistinguishable, just as two isomorphic groups are algebraically the same. The rubber-sheet intuition is that a homeomorphism stretches and bends without tearing (which would break continuity) or gluing (which would break the bijection, or the continuity of the inverse).

Examples:

- Any two open intervals are homeomorphic, by a linear stretch. More surprisingly, `(0, 1)` is homeomorphic to the whole real line, via `f(x) = tan(π(x - 1/2))`. Length is not a topological property.
- A circle, a square outline and a triangle outline are homeomorphic.
- The surface of a mug and the surface of a doughnut (a **torus**) are homeomorphic.
- A sphere and a cube's surface are homeomorphic.

To prove two spaces are **not** homeomorphic, you find a **topological invariant**, a property preserved by homeomorphisms, that one has and the other lacks. The next sections supply some: connectedness, compactness and the Euler characteristic. For instance, removing any one point from a circle leaves it in one piece, but removing an interior point from an interval splits it in two. A homeomorphism would match up these punctured spaces, so a circle and an interval are not homeomorphic.

## Connectedness

A space is **connected** if it cannot be split into two disjoint non-empty open sets. Intuitively, it is all in one piece. A stronger and more intuitive notion is **path-connectedness**: any two points can be joined by a continuous path inside the space. Path-connected spaces are connected; the converse fails for some strange examples, such as the "topologist's sine curve", but holds for nice spaces like open subsets of `R^n`.

Key facts:

- The connected subsets of `R` are exactly the intervals (of any kind, including single points and the whole line).
- **The continuous image of a connected space is connected.**

The second fact, combined with the first, is the **intermediate value theorem**: if `f` is continuous on `[a, b]`, its image is a connected subset of `R`, so an interval, so it contains every value between `f(a)` and `f(b)`. Calculus's familiar theorem is really a topological statement.

## Compactness

Compactness is the topological version of "finite size with no missing edges". The definition looks abstract. An **open cover** of a space is a collection of open sets whose union is the whole space. A space is **compact** if every open cover has a **finite subcover**: finitely many of the sets already cover everything.

Why should anyone care? Because compactness lets you pass from infinitely many local facts to finitely many, and so to a global conclusion. An example of failure: the open interval `(0, 1)` is covered by the sets `(1/n, 1)` for `n = 2, 3, 4, ...`, but any finite number of them only reaches down to some `1/N`, missing the points between 0 and `1/N`. So `(0, 1)` is not compact. The real line is not compact either: the intervals `(-n, n)` cover it, but no finite number do.

For subsets of `R^n` there is a concrete test, the **Heine-Borel theorem**: **a subset of `R^n` is compact if and only if it is closed and bounded.** So `[0, 1]`, a closed disc and a sphere are compact; `(0, 1)`, `R` and the open disc are not. (In general topological or metric spaces, "closed and bounded" is not enough; the open-cover definition is the real one.)

Two central facts:

- **The continuous image of a compact space is compact.**
- Hence the **extreme value theorem**: a continuous real function on a compact space (such as `[a, b]`) is bounded and attains its maximum and minimum. The image is a compact subset of `R`, so closed and bounded, so it contains its largest and smallest values. On `(0, 1)` this fails: `f(x) = 1/x` is unbounded, and `f(x) = x` has no maximum.

Compactness is also a topological invariant, which shows that `[0, 1]` is not homeomorphic to `R` or to `(0, 1)`.

## The Euler characteristic

Count the vertices `V`, edges `E` and faces `F` of a convex polyhedron and compute `V - E + F`:

| Polyhedron | `V` | `E` | `F` | `V - E + F` |
|---|---|---|---|---|
| Tetrahedron | 4 | 6 | 4 | 2 |
| Cube | 8 | 12 | 6 | 2 |
| Octahedron | 6 | 12 | 8 | 2 |
| Dodecahedron | 20 | 30 | 12 | 2 |
| Icosahedron | 12 | 30 | 20 | 2 |

Always 2. This is **Euler's polyhedron formula**. The reason is topological: every convex polyhedron's surface is homeomorphic to a sphere, and the number `V - E + F` does not depend on how a surface is cut into vertices, edges and faces, only on the surface itself. Subdividing a face by adding an edge adds one edge and one face, leaving `V - E + F` unchanged; adding a vertex in the middle of an edge adds one vertex and one edge, also unchanged.

This number is the **Euler characteristic** `χ` (chi). It is a topological invariant:

| Surface | `χ` |
|---|---|
| Sphere | 2 |
| Torus (one hole) | 0 |
| Surface with `g` holes | `2 - 2g` |
| Disc | 1 |
| Möbius strip | 0 |

So a sphere and a torus are not homeomorphic: their Euler characteristics differ.

A remarkable result, the **classification of surfaces**, says that every closed, connected surface (compact and without boundary) is homeomorphic to exactly one of: a sphere, a torus with `g` holes, or a non-orientable surface made by sewing together copies of the projective plane. For orientable ones (those with two distinct sides), the Euler characteristic alone decides which.

Topology began with a related puzzle. In 1736, Leonhard Euler showed that no walk through the city of Königsberg could cross each of its seven bridges exactly once, by noting that only the pattern of connections mattered, not distances or positions. This founded both graph theory and the habit of thinking topologically.

## Manifolds

A **manifold** of dimension `n` is a space that looks like ordinary `n`-dimensional space up close. Formally, a topological `n`-manifold is a space in which every point has an open neighbourhood homeomorphic to an open subset of `R^n`, together with two technical conditions (Hausdorff and second countable) that rule out pathological examples.

Examples:

- A circle is a 1-manifold: a small arc of it looks like a piece of a line.
- The surface of the Earth is a 2-manifold. That is why local maps work perfectly well, even though no single flat map can show the whole globe without tearing or overlap.
- The torus and every surface in the classification are 2-manifolds.

A figure-eight curve is **not** a manifold: at the crossing point, every small neighbourhood looks like a cross with four arms, not like a line.

The homeomorphisms from pieces of a manifold to `R^n` are called **charts**, and a collection covering the manifold is an **atlas**, just like an atlas of the world. When the charts overlap smoothly, we get a **smooth manifold**, on which calculus can be done; this is the setting of differential geometry and modern physics.

Manifolds also raise deep questions. The **Poincaré conjecture**, posed in 1904, says that every closed 3-manifold in which every loop can be shrunk to a point is homeomorphic to the 3-sphere. It was proved by Grigori Perelman in papers posted in 2002 and 2003.

In data science, the **manifold hypothesis** proposes that real high-dimensional data, such as images of faces, lie close to a manifold of much lower dimension inside the huge space of all possible pixel arrays. It is a working assumption rather than a theorem, but it helps explain why methods that learn low-dimensional representations work.

## Worked examples

**Example 1: checking a topology.** Let `X = {a, b, c}` and `T = {∅, {a}, {a, b}, X}`. Is `T` a topology?

1. `∅` and `X` are in `T`.
2. Unions: `{a} ∪ {a, b} = {a, b}`, and any union with `∅` or `X` gives a set already in `T`.
3. Intersections: `{a} ∩ {a, b} = {a}`, and intersections with `∅` or `X` give sets in `T`.
4. Yes, it is a topology. By contrast, `{∅, {a}, {b}, X}` is not: the union `{a, b}` is missing.

**Example 2: an interval homeomorphic to the line.** Show `(0, 1)` is homeomorphic to `R`.

1. Define `f(x) = tan(π(x - 1/2))`. As `x` runs from 0 to 1, the angle `π(x - 1/2)` runs from `-π/2` to `π/2`, and tangent runs from `-∞` to `+∞`, increasing all the way. So `f` is a continuous bijection onto `R`.
2. Its inverse `g(y) = 1/2 + arctan(y)/π` is also continuous.
3. Check one value: `f(0.75) = tan(π/4) = 1` and `g(1) = 1/2 + (π/4)/π = 0.75`.

**Example 3: Euler characteristic of a torus.** Draw a 3 × 3 grid of squares on a sheet, then glue the top edge to the bottom and the left edge to the right to make a torus.

1. After gluing, grid points on opposite edges coincide, leaving a 3 × 3 array of distinct vertices: `V = 9`.
2. Each vertex has one edge going right and one going down, with no duplicates after gluing: `E = 18`.
3. Faces: `F = 9`.
4. `χ = 9 - 18 + 9 = 0`, matching `2 - 2g` with `g = 1`. Any `n × m` grid gives `nm - 2nm + nm = 0`.

**Example 4: proving two spaces differ.** Show that `[0, 1]` and `(0, 1)` are not homeomorphic.

1. `[0, 1]` is closed and bounded in `R`, so compact by Heine-Borel.
2. `(0, 1)` is not compact (the cover by `(1/n, 1)` has no finite subcover).
3. Compactness is preserved by homeomorphisms, so no homeomorphism can exist.

## Common mistakes

- Thinking "closed" means "not open". Sets can be both (the whole space) or neither (`[0, 1)`).
- Defining continuity with images instead of preimages.
- Assuming a continuous bijection is automatically a homeomorphism. Wrapping `[0, 1)` once around a circle is a continuous bijection, but its inverse tears the circle open at one point and is not continuous.
- Using "closed and bounded" as the definition of compact in every space. It works in `R^n`, not in general.
- Calling any shape with a crossing a manifold. At a crossing point the space does not look locally like `R^n`.

## Key terms

- **Metric space**: a set with a distance function.
- **Open set**: in a metric space, a set containing a small ball around each of its points; in general, a member of the topology.
- **Topology**: a collection of open sets containing `∅` and `X` and closed under unions and finite intersections.
- **Continuous function**: one whose preimages of open sets are open.
- **Homeomorphism**: a continuous bijection with continuous inverse; topological sameness.
- **Topological invariant**: a property preserved by homeomorphisms.
- **Connected**: not splittable into two disjoint non-empty open sets.
- **Compact**: every open cover has a finite subcover; in `R^n`, closed and bounded.
- **Euler characteristic**: `χ = V - E + F` for a surface, independent of how it is divided up.
- **Genus**: the number of holes of a closed orientable surface; `χ = 2 - 2g`.
- **Manifold**: a space that locally looks like `R^n`.
- **Chart and atlas**: local homeomorphisms to `R^n` and a collection of them covering a manifold.

## Check yourself

1. Is the set of rational numbers open in `R`? Is it closed?
Answer: Neither. Every interval around a rational contains irrationals, so it is not open; every interval around an irrational contains rationals, so its complement is not open either.

2. What is the preimage of the open interval `(0, 1)` under `f(x) = x^2`, and is it open?
Answer: `(-1, 0) ∪ (0, 1)`, a union of open intervals, so open.

3. Explain why the letter `T` is not homeomorphic to the letter `I` (as shapes drawn with lines).
Answer: Removing the junction point of `T` leaves three pieces; removing any single point of `I` leaves at most two. A homeomorphism would preserve this count.

4. Which of these are compact: a closed disc, the open disc, the parabola `y = x^2`, a sphere?
Answer: The closed disc and the sphere (closed and bounded). The open disc is not closed, and the parabola is not bounded.

5. A polyhedron with one tunnel through it (a "picture frame") has `V = 16`, `E = 32`, `F = 16`. What is `χ`, and what does it tell you?
Answer: `16 - 32 + 16 = 0`, the Euler characteristic of a torus, consistent with one hole.

6. A soccer ball pattern has 12 pentagons and 20 hexagons. Using `χ = 2`, how many vertices does it have?
Answer: Faces `F = 32`. Each edge borders two faces: `E = (12 × 5 + 20 × 6)/2 = 90`. Then `V = 2 + E - F = 60`.

7. Why is the extreme value theorem true for continuous functions on `[a, b]` but not on `(a, b)`?
Answer: `[a, b]` is compact, so its continuous image is compact, hence closed and bounded, and contains its maximum and minimum. `(a, b)` is not compact; `f(x) = 1/(x - a)` is unbounded on it.

## Sources and further reading
- [English Wikipedia](https://en.wikipedia.org): articles "Topological space", "Homeomorphism", "Compact space", "Euler characteristic", "Manifold" and "Seven Bridges of Königsberg".
- [ProofWiki](https://proofwiki.org): proofs of the Heine-Borel theorem, the intermediate value theorem and the equivalence of ε-δ and open-set continuity in metric spaces.
- [nLab](https://ncatlab.org): advanced entries on topological spaces, compactness and manifolds from a modern viewpoint (link only).
- [MIT OpenCourseWare](https://ocw.mit.edu): course 18.901 Introduction to Topology, with lecture notes and problem sets.
