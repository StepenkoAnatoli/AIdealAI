---
title: Graphs
subject: 0541/graph-theory
order: 1
levels: [6]
sources: [proofwiki, wikipedia-en, wikibooks]
further_reading: [mit-ocw, book-of-proof]
---
# Graphs

A graph is the simplest model of a network: a set of things and a record of which pairs are connected. It describes road maps, friendships, the web, circuits, molecules and task dependencies. Graph theory studies what can be proved about such networks and which questions about them a computer can answer quickly. This lesson covers the basic vocabulary, degrees and the handshake lemma, paths and shortest-path search, trees and spanning trees, Euler and Hamilton paths, colouring, planar graphs and Euler's formula, and finally how graph ideas are used to study real-world networks.

## Graphs, vertices and edges

A **graph** `G` consists of a set `V` of **vertices** (nodes) and a set `E` of **edges**, each joining two vertices. Vertices joined by an edge are **adjacent** (neighbours). We draw vertices as dots and edges as lines, but only the pattern of connections matters, so one graph can be drawn in many ways.

Variations:

- A **simple graph** has no loops (edges from a vertex to itself) and no multiple edges; "graph" here means a simple graph.
- In a **directed graph** each edge has a direction, like a one-way street or a web link.
- In a **weighted graph** each edge carries a number, such as a distance or cost.

Some named graphs appear again and again:

| Graph | Description | Vertices | Edges |
|---|---|---|---|
| Path `P_n` | `n` vertices in a line | `n` | `n - 1` |
| Cycle `C_n` | `n` vertices in a ring (`n ≥ 3`) | `n` | `n` |
| Complete graph `K_n` | every pair joined | `n` | `n(n - 1)/2` |
| Complete bipartite `K_(m,n)` | two groups of `m` and `n`, every cross pair joined | `m + n` | `mn` |
| Cube graph `Q_3` | corners and edges of a cube | 8 | 12 |

Two graphs are **isomorphic** if a one-to-one correspondence between their vertices preserves adjacency: the same graph drawn differently. Computers store graphs as **adjacency lists** (each vertex's neighbours) or an **adjacency matrix** (an `n × n` table with 1 where two vertices are adjacent).

## Degree and the handshake lemma

The **degree** of a vertex is the number of edges incident to it. In a directed graph we distinguish in-degree (arrows in) and out-degree (arrows out).

**Handshake lemma.** In any graph, the sum of the degrees of all vertices equals twice the number of edges.

*Proof.* Count edge-ends. Each edge has two ends, so there are `2|E|` ends; each vertex `v` has `deg(v)` of them. Counting the same ends two ways gives the result. ∎

(At a party, the total of everyone's handshake counts is twice the number of handshakes.) Two corollaries:

- The number of vertices with **odd degree** is always even. (Odd numbers must come in pairs to give an even total.)
- A graph on 7 vertices in which every vertex has degree 3 cannot exist, since `7 × 3 = 21` is odd.

In `K_n` every degree is `n - 1`, so the degree sum is `n(n - 1)` and there are `n(n - 1)/2` edges, matching the table.

## Paths, connectivity and shortest paths

A **walk** is a sequence of vertices in which each consecutive pair is joined by an edge. A **path** is a walk that never repeats a vertex. A **cycle** is a walk that returns to its start, with at least three vertices and no other repeats. A graph is **connected** if every two vertices are joined by a path; otherwise it splits into **connected components**.

The **distance** between two vertices is the number of edges on a shortest path between them, or, in a weighted graph, the smallest total weight. Two fundamental algorithms find shortest paths:

- **Breadth-first search (BFS)**, for unweighted graphs, explores outward from the start in layers: first all neighbours (distance 1), then their unvisited neighbours (distance 2), and so on.
- **Dijkstra's algorithm** (Edsger Dijkstra, 1959) handles non-negative weights. It keeps a tentative distance for each vertex; at each step it finalises the unfinished vertex with the smallest tentative distance and lowers its neighbours' tentative distances if a route through it is shorter (see the worked example).

Route planners and many internet routing protocols rely on algorithms of this kind.

A graph is **bipartite** if its vertices split into two groups with every edge going between the groups (like jobs and applicants, or students and courses). A useful theorem: **a graph is bipartite if and only if it has no cycle of odd length.** So the hexagon `C_6` is bipartite, but the pentagon `C_5` is not.

## Trees and spanning trees

A **tree** is a connected graph with no cycles, like a family tree or a folder structure. A vertex of degree 1 in a tree is a **leaf**.

For a graph `T` with `n` vertices, the following are equivalent; any one of them can serve as the definition of a tree:

- `T` is connected and has no cycles.
- `T` is connected and has exactly `n - 1` edges.
- `T` has no cycles and has exactly `n - 1` edges.
- Between any two vertices of `T` there is exactly one path.

Every tree with at least 2 vertices has at least 2 leaves, and removing any edge disconnects it. **Cayley's formula** says that the number of different trees on `n` labelled vertices is `n^(n-2)`; for 4 vertices that is `4^2 = 16`.

A **spanning tree** of a connected graph is a tree that uses all the vertices and some of the edges. Every connected graph has one: keep deleting edges that lie on cycles until no cycles remain. In a weighted graph, a **minimum spanning tree** is a spanning tree of smallest total weight; it answers questions like "what is the cheapest way to connect all these towns by cable?". **Kruskal's algorithm** finds one greedily: sort the edges by weight, and add each edge in turn unless it would create a cycle. **Prim's algorithm** instead grows a single tree from one vertex, always adding the cheapest edge leaving the tree. Both provably give a minimum spanning tree, a rare case where greed is optimal.

## Euler and Hamilton paths

**Euler paths.** Graph theory is usually said to begin with Leonhard Euler's 1736 solution of the Königsberg bridges puzzle: could a walker cross each of the city's seven bridges exactly once? Euler replaced land areas by vertices and bridges by edges and asked for a walk using every edge exactly once, now called an **Euler trail** (an **Euler circuit** if it ends where it starts).

**Euler's theorem.** A connected graph has an Euler circuit if and only if every vertex has even degree. It has an Euler trail that is not a circuit if and only if exactly two vertices have odd degree; the trail must start at one of them and end at the other.

Why the condition is necessary: each pass through a vertex uses one edge in and one out, so the edges there pair off, except at the start and end. In Königsberg all four land areas had odd degree, so no such walk exists. Sufficiency takes a little more work. The theorem settles "draw it without lifting your pen" puzzles and helps plan routes covering every street, such as snow-ploughing.

**Hamilton paths.** A **Hamilton path** visits every *vertex* exactly once; a **Hamilton cycle** also returns to the start. They are named after William Rowan Hamilton, who in 1857 marketed a puzzle about such a cycle on a dodecahedron. The question sounds like Euler's but is far harder: deciding whether a graph has a Hamilton cycle is **NP-complete**, meaning no efficient algorithm is known, and finding one would settle the famous P versus NP question.

**Dirac's theorem** (1952) gives a sufficient condition: a simple graph with `n ≥ 3` vertices, each of degree at least `n/2`, has a Hamilton cycle. It is not necessary: `C_10` has every degree 2, yet is itself a Hamilton cycle.

The **travelling salesman problem** (find the shortest Hamilton cycle in a weighted graph) is a famous hard optimisation problem.

## Colouring

A **proper colouring** gives each vertex a colour so that adjacent vertices get different colours. The smallest number of colours needed is the **chromatic number** `χ(G)`.

- `χ(K_n) = n`, since every vertex touches every other.
- A graph with at least one edge has `χ = 2` exactly when it is bipartite.
- An odd cycle needs 3 colours; an even cycle needs 2.
- If the largest degree is `Δ`, then `χ(G) ≤ Δ + 1`: colour the vertices one at a time, each time using a colour not used by its at most `Δ` neighbours (the **greedy algorithm**).

Colouring models conflicts. If vertices are exams and edges join exams sharing a student, a `k`-colouring is a clash-free timetable with `k` slots. Radio frequencies and processor registers are assigned the same way. Finding the chromatic number of a general graph is computationally hard.

**The four colour theorem.** Any map drawn on a plane, with countries as connected regions, can be coloured with four colours so that countries sharing a border have different colours. In graph terms: every planar graph has chromatic number at most 4. Conjectured in 1852, it was proved by Kenneth Appel and Wolfgang Haken in 1976 with a computer checking many cases, the first major theorem whose proof depended essentially on a computer. A proof was fully checked by a computer proof assistant in 2005.

## Planar graphs and Euler's formula

A graph is **planar** if it can be drawn in the plane with no edges crossing. A planar drawing divides the plane into regions called **faces**, including the unbounded outer face.

**Euler's formula.** For any connected planar graph drawn without crossings,

`V - E + F = 2`,

where `V`, `E` and `F` are the numbers of vertices, edges and faces. For the cube graph, `8 - 12 + 6 = 2`. For a tree, `F = 1` (only the outer face) and `E = V - 1`, so `V - (V - 1) + 1 = 2`. It is proved by induction: deleting an edge on a cycle merges two faces, lowering `E` and `F` together, until a tree remains.

Combined with a little counting, the formula shows that planar graphs cannot have too many edges. In a simple planar graph with `V ≥ 3`, each face is bounded by at least 3 edges and each edge borders at most 2 faces, so `3F ≤ 2E`. Substituting into Euler's formula gives

`E ≤ 3V - 6`.

This proves at once that `K_5` is **not planar**: it has `V = 5` and `E = 10`, but `3 × 5 - 6 = 9 < 10`. For `K_(3,3)` (the "three houses and three utilities" puzzle), there are no triangles because the graph is bipartite, so each face has at least 4 edges, giving `E ≤ 2V - 4 = 8`; but `K_(3,3)` has 9 edges, so it is not planar either.

**Kuratowski's theorem** (1930) says these two are the only obstacles: a graph is planar if and only if it does not contain a subdivision of `K_5` or `K_(3,3)` (a copy of one of them in which edges may be replaced by paths). 

## Networks in the real world

Since the late 1990s, **network science** has applied graph theory to very large real networks.

- **Small worlds.** In Stanley Milgram's 1960s experiments, letters passed between acquaintances across the United States; chains that arrived typically took around five or six steps, hence "six degrees of separation". Duncan Watts and Steven Strogatz showed in 1998 that mostly local links plus a few random long-range ones give both tight neighbourhoods and short distances: a small-world network.
- **Hubs.** In many real networks, such as the web and citation networks, most vertices have few links while a few hubs have enormous numbers. Albert-László Barabási and Réka Albert proposed in 1999 that "preferential attachment", in which new vertices tend to link to already popular ones, produces this pattern. How closely real networks follow their exact "scale-free" mathematical form is still debated among researchers.
- **Ranking.** Google's original PageRank, described by Sergey Brin and Larry Page in 1998, treats the web as a directed graph and scores a page highly if highly scored pages link to it.
- **Other uses.** Disease spread is modelled on contact graphs, power grids are checked for weak points, and knowledge graphs in AI store facts as labelled edges ("Paris -capital of-> France").

## Worked examples

**Example 1: Dijkstra's algorithm.** A weighted graph has edges A-B 4, A-C 2, B-C 1, B-D 5, C-D 8, C-E 10, D-E 2. Find the shortest distance from A to every vertex.

1. Start: A = 0; all others unknown (infinity).
2. Finalise A (0). Update neighbours: B = 4, C = 2.
3. Smallest unfinished is C (2). Finalise it. Update: B via C is `2 + 1 = 3 < 4`, so B = 3; D = `2 + 8 = 10`; E = `2 + 10 = 12`.
4. Smallest unfinished is B (3). Finalise it. Update: D via B is `3 + 5 = 8 < 10`, so D = 8.
5. Smallest unfinished is D (8). Finalise it. Update: E via D is `8 + 2 = 10 < 12`, so E = 10.
6. Finalise E (10). Result: A 0, C 2, B 3, D 8, E 10. The shortest route to E is A-C-B-D-E.

**Example 2: Kruskal's algorithm on the same graph.** Sort edges by weight: B-C 1, A-C 2, D-E 2, A-B 4, B-D 5, C-D 8, C-E 10.

1. Take B-C (1), A-C (2), D-E (2): no cycles yet.
2. A-B (4) would close the cycle A-B-C: skip.
3. Take B-D (5): it joins the two pieces {A, B, C} and {D, E}. Now we have 4 edges on 5 vertices, a spanning tree.
4. The remaining edges would all create cycles. Total weight: `1 + 2 + 2 + 5 = 10`.

**Example 3: Euler trail.** In the same graph (ignoring weights), the degrees are A 2, B 3, C 4, D 3, E 2.

1. Check the handshake lemma: `2 + 3 + 4 + 3 + 2 = 14 = 2 × 7`, and there are 7 edges.
2. Exactly two vertices, B and D, have odd degree. So there is an Euler trail, from B to D, but no Euler circuit.
3. One such trail: B-A-C-B-D-C-E-D. It uses each of the 7 edges exactly once.

## Common mistakes

- Confusing Euler paths (every edge once) with Hamilton paths (every vertex once).
- Thinking the drawing is the graph: a graph drawn with crossings may still be planar.
- Using `E ≤ 3V - 6` to prove a graph *is* planar. It is only a necessary condition; passing it proves nothing.
- Applying Euler's formula to a disconnected graph without adjusting it (the general form is `V - E + F = 1 + c` for `c` components).
- Treating Dirac's condition as necessary for a Hamilton cycle.
- Running Dijkstra's algorithm on graphs with negative edge weights, where it can give wrong answers.

## Key terms

- **Graph**: a set of vertices with edges joining pairs of them.
- **Degree**: the number of edges at a vertex.
- **Handshake lemma**: the degree sum equals twice the number of edges.
- **Tree**: a connected graph with no cycles; it has `n - 1` edges on `n` vertices.
- **Spanning tree**: a tree containing every vertex of a graph.
- **Euler trail / circuit**: a walk using every edge exactly once (returning to the start, for a circuit).
- **Hamilton cycle**: a cycle visiting every vertex exactly once.
- **Chromatic number**: the fewest colours in a proper vertex colouring.
- **Bipartite graph**: a graph whose vertices split into two groups with all edges between groups.
- **Planar graph**: a graph that can be drawn without crossing edges.
- **Euler's formula**: `V - E + F = 2` for connected planar graphs.

## Check yourself

1. How many edges does `K_8` have?
Answer: `8 × 7 / 2 = 28`.

2. Can a graph have degree sequence 3, 3, 3, 2, 2?
Answer: No. The sum is 13, which is odd, but it must equal twice the number of edges.

3. A tree has 15 vertices. How many edges does it have?
Answer: 14.

4. Does `K_4` have an Euler circuit?
Answer: No. Every vertex has degree 3, which is odd (in fact all four are odd, so there is not even an Euler trail).

5. What is the chromatic number of the cycle `C_7`, and why?
Answer: 3. It is an odd cycle, so not bipartite, and three colours suffice by alternating two colours and using a third for the last vertex.

6. A connected planar graph has 10 vertices and 15 edges. How many faces does any crossing-free drawing have?
Answer: `F = 2 - V + E = 2 - 10 + 15 = 7`.

7. Explain in one sentence why `K_5` is not planar.
Answer: A simple planar graph with 5 vertices has at most `3 × 5 - 6 = 9` edges, but `K_5` has 10.

## Sources and further reading
- [MIT OpenCourseWare](https://ocw.mit.edu): the graph theory lectures of 6.042J Mathematics for Computer Science, and 6.006 Introduction to Algorithms for BFS and Dijkstra's algorithm.
- [ProofWiki](https://proofwiki.org): proofs of the handshake lemma, Euler's formula for planar graphs, the characterisations of trees and the non-planarity of `K_5` and `K_(3,3)`.
- [Richard Hammack, Book of Proof](https://www.people.vcu.edu/~rhammack/BookOfProof/): background on proof by induction and counting used throughout graph theory (read online; link only).
- [English Wikipedia](https://en.wikipedia.org): articles "Seven Bridges of Königsberg", "Dijkstra's algorithm", "Four color theorem", "Planar graph" and "Small-world network".
- [Wikibooks](https://en.wikibooks.org): the book "Graph Theory" for more exercises (check each chapter's quality).
