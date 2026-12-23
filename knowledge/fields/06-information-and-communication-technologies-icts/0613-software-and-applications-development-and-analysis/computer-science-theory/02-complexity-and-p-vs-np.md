---
title: Complexity and P versus NP
subject: 0613/computer-science-theory
order: 2
levels: [7]
sources: [wikipedia-en, arxiv, python-docs]
further_reading: [mit-ocw]
---
# Complexity and P versus NP

Computability theory asks which problems can be solved at all. **Complexity theory** asks which can be solved *efficiently*, and the line between "efficient" and "hopelessly slow" runs through many problems people care about: scheduling, routing, packing, circuit design and cryptography. This lesson defines time complexity classes, the classes P and NP, polynomial-time reductions and NP-completeness, and explains the famous open question of whether P equals NP, together with what is and is not known and what practitioners do when they meet a hard problem.

## Measuring time

Complexity is measured as a function of the **input size** n, usually the number of bits or symbols needed to write the input down. The **running time** of an algorithm is the number of basic steps it takes in the worst case, as a function of n, described with **big-O notation**: O(f(n)) means "at most a constant times f(n) for large enough n". So 3n² + 5n + 7 is O(n²): constants and lower-order terms are dropped.

The machine model barely matters here: any reasonable model (a Turing machine, a random-access machine, a real computer with unlimited memory) can simulate any other with at most a **polynomial** slowdown. So complexity theory draws its main line between polynomial and non-polynomial growth.

Growth rates separate quickly. The table below gives approximate step counts.

| n | n log₂ n | n² | 2ⁿ | n! |
|---|---|---|---|---|
| 10 | 33 | 100 | about 1.02 × 10³ | about 3.63 × 10⁶ |
| 20 | 86 | 400 | about 1.05 × 10⁶ | about 2.43 × 10¹⁸ |
| 40 | 213 | 1,600 | about 1.1 × 10¹² | about 8.16 × 10⁴⁷ |
| 80 | 506 | 6,400 | about 1.21 × 10²⁴ | about 7.16 × 10¹¹⁸ |

At a billion steps per second, 6,400 steps take a few microseconds, 2⁴⁰ steps about 18 minutes, and 2⁸⁰ steps about 38 million years. Faster hardware barely helps: doubling the speed lets a 2ⁿ algorithm handle just one more item.

## Complexity classes and P

A **complexity class** is a set of decision problems (yes/no questions) that can be solved within some resource bound. For a function t(n), TIME(t(n)) is the class of problems some algorithm decides in O(t(n)) steps.

The most important class is **P**, the problems decidable in **polynomial time**, O(nᵏ) for some fixed k. Examples:

- Is a list sorted? Can a list be sorted? (O(n log n) by merge sort)
- Is there a path from vertex s to vertex t in a graph? (breadth-first search, linear time)
- What is the shortest path, and is it shorter than k? (Dijkstra's algorithm)
- Is a number prime? (in P since the AKS algorithm of 2002, a celebrated result)
- Is there a perfect matching in a graph? (Edmonds' algorithm)

P is the formal version of "efficiently solvable". This is an idealisation (an O(n¹⁰⁰) algorithm is useless, and an exponential one can be fine for small inputs), but polynomial algorithms for natural problems usually have small exponents, and the class is robust: the same on every reasonable machine model, and closed under combining polynomial algorithms.

Other classes you will meet:

- **EXP**: problems decidable in time 2^(nᵏ) for some k. The **time hierarchy theorem** proves that more time genuinely allows more problems to be solved, and in particular P ≠ EXP: some problems provably need exponential time.
- **PSPACE**: problems decidable using a polynomial amount of memory, with no limit on time. Deciding who wins certain generalised board games lies here.
- The known containments are P ⊆ NP ⊆ PSPACE ⊆ EXP. Because P ≠ EXP, at least one of these inclusions is strict, but nobody knows which.

## NP: easy to check

Many problems share a striking pattern: finding a solution seems to need a vast search, but **checking** a proposed solution is easy.

- **Subset sum**: given numbers and a target, is there a subset adding up to the target? With 50 numbers there are 2⁵⁰ subsets, but given a subset you can add it up in moments.
- **Boolean satisfiability (SAT)**: given a logical formula such as `(x or not y) and (y or z) and (not x or not z)`, is there a true/false assignment making it true? Checking an assignment is just evaluating the formula.
- **Graph colouring**: can a map's regions be coloured with 3 colours so that neighbours differ?
- **Travelling salesperson (decision version)**: is there a tour visiting every city once with total length at most k?

**NP** is the class of decision problems where every yes-instance has a **certificate** (a proposed solution, also called a witness) of polynomial length that can be **verified** in polynomial time. No-instances need have no certificate. The name stands for **nondeterministic polynomial time**: equivalently, these are the problems a nondeterministic Turing machine, one that can "guess" the certificate, solves in polynomial time. (NP does *not* mean "not polynomial".)

Every problem in P is in NP: the verifier can simply ignore the certificate and solve the problem. So P ⊆ NP. The question is whether the inclusion is strict.

A related class is **coNP**, the problems whose *no*-instances have short certificates. "Is this formula false under every assignment?" is in coNP: to show the answer is no, exhibit one satisfying assignment. Whether NP = coNP is also open.

## Reductions and NP-completeness

A **polynomial-time reduction** from problem A to problem B is a polynomial-time procedure that converts any instance x of A into an instance f(x) of B with the same answer. Written A ≤ₚ B, it means "A is no harder than B": a fast algorithm for B would give one for A, by converting and then solving.

A problem B is **NP-hard** if every problem in NP reduces to it, and **NP-complete** if it is NP-hard *and* in NP itself. NP-complete problems are therefore the hardest problems in NP: if any one of them has a polynomial-time algorithm, then every problem in NP does, and P = NP.

It is not obvious that any NP-complete problem exists. The breakthrough was the **Cook–Levin theorem**: Stephen Cook (1971) and, independently, Leonid Levin (published 1973) proved that SAT is NP-complete. The idea of the proof: the run of any polynomial-time verifier on any input can be described by a large but polynomial-size Boolean formula that is satisfiable exactly when some certificate makes the verifier accept.

Once one problem is NP-complete, others follow by chains of reductions. To show a new problem C is NP-complete you:

1. show C is in NP (give a polynomial verifier), and
2. reduce a known NP-complete problem to C.

In 1972 Richard Karp used this method to show that 21 well-known combinatorial problems were NP-complete, including clique, vertex cover, Hamiltonian cycle, graph colouring and a version of the knapsack problem. Thousands more are now known, across scheduling, logistics, biology, puzzles and games. The 1979 book by Garey and Johnson, *Computers and Intractability*, became the standard catalogue.

A useful picture: if P ≠ NP, the class NP contains P at the bottom, the NP-complete problems at the top, and, by a theorem of Richard Ladner (1975), problems strictly in between. Integer factoring and graph isomorphism are natural candidates for that middle ground: both are in NP, but neither is known to be NP-complete or to be in P. (In 2015 László Babai announced a quasi-polynomial-time algorithm for graph isomorphism, much faster than any previously known but not proved polynomial.)

## The P versus NP question

**Does P = NP?** In words: if a solution can always be checked quickly, can it always be found quickly?

Most researchers believe P ≠ NP. Reasons often given:

- Decades of effort on thousands of NP-complete problems have produced no polynomial algorithm for any of them, though one success would solve them all.
- P = NP would mean that recognising a good proof, design or answer is no harder than producing one, which contradicts everyday experience of creativity.
- Much of modern cryptography assumes that certain problems are easy to check but hard to solve. That needs P ≠ NP (though P ≠ NP alone is not enough: cryptography needs problems that are hard on *typical* instances, not just the worst ones).

But belief is not proof. The question was formally posed in 1971, and in 2000 the Clay Mathematics Institute listed it among its seven Millennium Prize Problems, with a prize of one million US dollars for a solution. Researchers have also proved that several broad proof techniques (known as relativisation, natural proofs and algebrisation) cannot settle the question on their own, which helps explain why it has resisted attack. Announced "proofs" in either direction appear regularly, often as preprints; to date (December 2026) none has been accepted by the research community.

## Living with hard problems

An NP-completeness result does not mean "give up". It means "stop looking for an algorithm that is fast and exactly right on every input" and choose a trade-off:

- **Exact but exponential, with clever pruning.** Branch-and-bound, integer linear programming and modern **SAT solvers** routinely solve industrial instances with millions of variables, because real inputs have structure that worst-case analysis ignores. SAT solvers are used to verify hardware designs and to find bugs in software.
- **Approximation algorithms** with guaranteed quality. For vertex cover, taking both ends of each edge in a maximal matching gives a cover at most twice the optimal size, in linear time.
- **Heuristics** without guarantees but good typical results: greedy methods, local search, simulated annealing, genetic algorithms.
- **Special cases** that are in P: 2-SAT (each clause has two literals) is solvable in linear time even though 3-SAT is NP-complete; colouring with 2 colours is easy while 3 colours is NP-complete.
- **Fixed-parameter algorithms**, which are exponential only in a small parameter such as the size of the answer.

A practical skill is recognising a disguised NP-complete problem (timetabling, packing trucks, choosing a team under constraints) so that you reach for these tools instead of a perfect fast algorithm.

## Worked examples

**Example 1: checking versus searching for subset sum.**

```python
from itertools import combinations

def verify(numbers, target, certificate):
    """Polynomial-time check of a proposed answer (a list of positions)."""
    return (len(set(certificate)) == len(certificate)
            and all(0 <= i < len(numbers) for i in certificate)
            and sum(numbers[i] for i in certificate) == target)

def solve(numbers, target):
    """Brute force: try all 2^n subsets of positions."""
    tried = 0
    for size in range(len(numbers) + 1):
        for subset in combinations(range(len(numbers)), size):
            tried += 1
            if sum(numbers[i] for i in subset) == target:
                return list(subset), tried
    return None, tried

nums = [34, 4, 12, 5, 2, 27]
print(verify(nums, 21, [1, 2, 3]))
print(verify(nums, 21, [0, 4]))
print(solve(nums, 41))
print(solve(nums, 3))
```

Output:

```
True
False
([0, 3, 4], 30)
(None, 64)
```

The certificate `[1, 2, 3]` picks 4 + 12 + 5 = 21, so it verifies; `[0, 4]` gives 34 + 2 = 36, so it fails. Verification takes time roughly proportional to n. Search for 41 finds 34 + 5 + 2 after trying 30 subsets (1 empty, 6 singles, 15 pairs and 8 triples). For target 3 there is no answer, and proving that by brute force means trying all 2⁶ = 64 subsets. With 60 numbers that would be 2⁶⁰, about 1.15 × 10¹⁸ subsets. (Subset sum does have a dynamic-programming algorithm running in time proportional to n times the target, which is fast when the numbers are small; that does not contradict NP-completeness, because the target's *value* can be exponential in the number of bits used to write it.)

**Example 2: a reduction between independent set and vertex cover.** In a graph, an **independent set** is a set of vertices with no edge between any two of them; a **vertex cover** is a set of vertices touching every edge. Claim: S is independent exactly when the remaining vertices V − S form a cover. Proof: an edge with both ends in S would be an edge not touched by V − S, and vice versa. So a graph with n vertices has an independent set of size at least k if and only if it has a vertex cover of size at most n − k. The conversion is trivial, so INDEPENDENT-SET ≤ₚ VERTEX-COVER, and since independent set is NP-complete, so is vertex cover.

```python
from itertools import combinations

# A small graph: a 5-cycle 0-1-2-3-4-0 plus the chord 1-3.
V = range(5)
E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 3)]

def independent(S):
    return all(not (u in S and v in S) for u, v in E)

def cover(C):
    return all(u in C or v in C for u, v in E)

def largest(pred):
    for k in range(len(V), -1, -1):
        for S in combinations(V, k):
            if pred(set(S)):
                return set(S)

def smallest(pred):
    for k in range(len(V) + 1):
        for S in combinations(V, k):
            if pred(set(S)):
                return set(S)

I = largest(independent)
C = smallest(cover)
print("max independent set:", sorted(I))
print("min vertex cover:  ", sorted(C))
print("complement of I is a cover:", cover(set(V) - I))
print(len(I) + len(C) == len(V))
```

Output:

```
max independent set: [0, 2]
min vertex cover:   [0, 1, 3]
complement of I is a cover: True
True
```

The largest independent set has 2 vertices and the smallest cover 5 − 2 = 3, as the reduction predicts.

**Example 3: what a polynomial algorithm for SAT would imply.** Suppose someone found an O(n⁴) algorithm for SAT. Take any NP problem, say 3-colouring. By the Cook–Levin construction (or a direct reduction), a graph is converted in polynomial time, say O(m³) for a graph of size m, into a formula of polynomial size, say O(m²), that is satisfiable exactly when the graph is 3-colourable. Running the SAT algorithm on a formula of size O(m²) takes O((m²)⁴) = O(m⁸) steps. Total O(m³ + m⁸) = O(m⁸): polynomial. The same argument works for every problem in NP, so P would equal NP.

## Common mistakes

- Reading NP as "not polynomial". It means nondeterministic polynomial time, and P is inside NP.
- Reducing in the wrong direction. To show a new problem C is hard, reduce a known hard problem *to* C, not C to the known problem.
- Believing NP-complete means "impossible in practice". Many instances are solved daily by SAT solvers, integer programming and heuristics.
- Treating "no fast algorithm is known" as "it is proved that none exists". For NP-complete problems, no super-polynomial lower bound has been proved.
- Forgetting that input size is measured in bits, which makes a pseudo-polynomial algorithm (like subset sum's dynamic programming) look polynomial when it is not.
- Assuming factoring is NP-complete. It is in NP, but is not known to be NP-complete, and most researchers doubt that it is.

## Key terms

- **time complexity**: the number of steps an algorithm needs as a function of input size, in the worst case.
- **complexity class**: a set of problems solvable within a resource bound.
- **P**: problems solvable in polynomial time.
- **NP**: decision problems whose yes-answers have certificates verifiable in polynomial time.
- **coNP**: problems whose no-answers have polynomial-time verifiable certificates.
- **certificate (witness)**: a proposed solution for a verifier to check.
- **polynomial-time reduction**: a fast conversion of instances of one problem into instances of another with the same answer.
- **NP-hard**: at least as hard as every problem in NP.
- **NP-complete**: NP-hard and also in NP.
- **Cook–Levin theorem**: SAT is NP-complete.
- **EXP / PSPACE**: solvable in exponential time / polynomial space.
- **approximation algorithm**: a fast algorithm with a proven bound on how far its answer is from optimal.
- **pseudo-polynomial**: polynomial in the numeric value of the input rather than its length in bits.

## Check yourself

1. Is 5n³ + 100n² + 7 in O(n³)? Is it in O(n²)?
Answer: yes, it is O(n³); no, it is not O(n²), because the n³ term eventually dominates any constant times n².

2. Why is every problem in P also in NP?
Answer: the verifier can ignore the certificate and solve the problem itself in polynomial time.

3. Give a certificate for "this graph has a Hamiltonian cycle" and say how to check it.
Answer: the cycle as an ordering of the vertices; check every vertex appears exactly once and each consecutive pair, including last to first, is joined by an edge, which takes polynomial time.

4. You know problem A is NP-complete and have found a polynomial reduction from A to your problem B, and B is in NP. What can you conclude?
Answer: B is NP-complete.

5. If a polynomial-time algorithm were found for vertex cover, what would follow?
Answer: P = NP, because vertex cover is NP-complete and every NP problem reduces to it.

6. 2-colouring and 3-colouring look similar. Which is known to be in P?
Answer: 2-colouring (it amounts to checking whether the graph is bipartite, in linear time); 3-colouring is NP-complete.

7. What is the status of the P versus NP question as of December 2026?
Answer: still open; most researchers believe P ≠ NP, it is a Clay Millennium Prize Problem, and no claimed proof has been accepted.

8. An algorithm runs in 2ⁿ steps. If computers become 1,024 times faster, how much larger an input can it handle in the same time?
Answer: 1,024 = 2¹⁰, so inputs only 10 items larger.

## Sources and further reading
- [MIT OpenCourseWare](https://ocw.mit.edu): the course "Theory of Computation" (18.404J / 6.840J), lectures on time complexity, P, NP, NP-completeness and the Cook–Levin theorem; the algorithms courses for reductions in practice.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "P versus NP problem", "NP-completeness", "Cook–Levin theorem", "Karp's 21 NP-complete problems" and "Time hierarchy theorem".
- [arXiv preprints](https://arxiv.org): the computational complexity section (cs.CC) for current research, including Babai's 2015 graph isomorphism paper; read claimed P versus NP proofs there with great caution.
- [Python documentation](https://docs.python.org/3/): `itertools.combinations`, used in the examples.
