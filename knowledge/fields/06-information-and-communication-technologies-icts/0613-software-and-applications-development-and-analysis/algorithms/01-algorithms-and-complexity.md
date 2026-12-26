---
title: Algorithms and complexity
subject: 0613/algorithms
order: 1
levels: [6]
sources: [open-data-structures, python-docs, wikipedia-en]
further_reading: [mit-ocw, sicp]
---
# Algorithms and complexity

An algorithm is a precise recipe for solving a problem, and a data structure is a way of organising data so that an algorithm can use it efficiently. This lesson explains what counts as an algorithm, how computer scientists measure an algorithm's cost with big-O notation, and the core data structures every programmer should know: arrays, linked lists, stacks, queues, hash tables, trees and graphs. Code is in Python.

## What is an algorithm?

An **algorithm** is a finite sequence of well-defined steps that takes some input and produces an output, solving every instance of a problem. The word comes from the name of the ninth-century Persian mathematician Muhammad ibn Musa al-Khwarizmi. A good algorithm has these properties:

- **Finite**: it stops after a finite number of steps for every valid input.
- **Definite**: each step is exact, with no room for interpretation.
- **Correct**: it gives the right output for every valid input, not just the examples you tried.

One of the oldest algorithms still in use is **Euclid's algorithm** for the greatest common divisor (gcd) of two whole numbers, from Euclid's *Elements*. It rests on one fact: gcd(a, b) = gcd(b, a mod b), and gcd(a, 0) = a.

An algorithm is the idea; a program is one way of writing it in one language. To argue that an algorithm is correct we often use a **loop invariant**: a statement that is true before the loop starts, stays true after every pass, and gives the answer when the loop ends. For Euclid's algorithm the invariant is "the gcd of the current pair equals the gcd of the original pair".

## Measuring cost: big-O notation

How fast is an algorithm? Stopwatch timings depend on the machine, so instead we count the number of basic steps as a function of the **input size** n (for example, the length of a list) and ask how that count *grows* as n grows.

**Big-O notation** describes that growth while ignoring constant factors and smaller terms. If an algorithm takes 3n² + 5n + 2 steps, we say it is O(n²), because for large n the n² term dominates. Formally, f(n) is O(g(n)) if there are constants c and n₀ such that f(n) ≤ c · g(n) for all n ≥ n₀.

| Class | Name | Example | Steps when n = 10 | n = 1,000 | n = 1,000,000 |
|---|---|---|---|---|---|
| O(1) | constant | read `list[i]` | 1 | 1 | 1 |
| O(log n) | logarithmic | binary search | about 3.3 | about 10 | about 20 |
| O(n) | linear | scan a list | 10 | 1,000 | 1,000,000 |
| O(n log n) | linearithmic | merge sort | about 33 | about 9,966 | about 19,931,569 |
| O(n²) | quadratic | compare all pairs | 100 | 1,000,000 | 10¹² |
| O(2ⁿ) | exponential | try every subset | 1,024 | a 302-digit number | far too large to write |

(Logarithms here are base 2.) A computer doing a billion simple steps per second finishes 10¹² steps in about 17 minutes, but no computer will ever finish 2¹⁰⁰⁰. For large n, a better algorithm beats a faster machine.

Some refinements:

- **Worst, best and average case.** A search may succeed at once or need every item. Big-O statements usually mean the worst case.
- **Big-Omega (Ω)** gives a lower bound and **big-Theta (Θ)** a tight bound (both upper and lower).
- **Space complexity** measures extra memory used, in the same notation.
- **Amortised cost** averages over a long sequence of operations.

Rules of thumb for reading code: a single loop over n items is O(n); two nested loops over the same items are O(n²); repeatedly halving the problem gives O(log n); doing an O(log n) step for each of n items gives O(n log n).

## Arrays and linked lists

An **array** stores items in one continuous block of memory. The address of item i is start + i × size, so reading or writing any position is **O(1)**, but inserting or deleting in the middle shifts every later item: O(n). Python's `list` is a **dynamic array**: it keeps some spare capacity at the end so that appending is O(1) amortised, while `insert(0, x)` is O(n).

A **linked list** stores each item in a separate **node** that also holds a reference (a pointer) to the next node. The list remembers the first node, the **head**. Adding or removing at the front is O(1), because only one reference changes, but reaching item i means following i links: O(n). In a **doubly linked list** each node also points back, so with a tail pointer both ends support O(1) removal.

| Operation | Dynamic array | Singly linked list |
|---|---|---|
| read item i | O(1) | O(n) |
| add/remove at end | O(1) amortised | O(1) to add if a tail pointer is kept |
| add/remove at front | O(n) | O(1) |
| search for a value | O(n) | O(n) |

Arrays also use the CPU cache well, so in practice they often beat linked lists even when the big-O is the same.

## Stacks and queues

These are **abstract data types**, defined by their operations rather than how they are built. A **stack** is last in, first out (**LIFO**), like a pile of plates. `push` adds to the top, `pop` removes from the top, and `peek` looks at the top. All are O(1). Uses include the call stack, undo history and checking that brackets are balanced. A Python list works as a stack using `append` and `pop`.

A **queue** is first in, first out (**FIFO**), like people waiting in line. `enqueue` adds at the back, `dequeue` removes from the front. Queues model waiting: print jobs, server requests, and breadth-first search. Using a Python list as a queue is a mistake, because `pop(0)` is O(n); use `collections.deque`, which supports O(1) operations at both ends. A **priority queue** always removes the item with the highest priority (or lowest key) first; it is usually built as a **heap** and Python offers one in the `heapq` module, with O(log n) insert and remove.

## Hash tables

A **hash table** stores key–value pairs and finds a value by its key in **O(1) on average**, regardless of how many items it holds. Python's `dict` and `set` are hash tables.

The idea: keep an array of **buckets**. A **hash function** turns any key into a number, and that number modulo the array length chooses a bucket. A good hash function spreads keys evenly.

Two different keys can land in the same bucket; this is a **collision**. One standard fix, **chaining**, keeps a short list in each bucket. Another, **open addressing**, looks for the next free slot by a fixed rule. When the table gets too full (its **load factor**, items divided by buckets, passes a limit), it is **resized**, usually doubled, and every key is placed again. Resizing costs O(n) but happens rarely, so insertion stays O(1) amortised.

The O(1) is an average. If many keys collide, a lookup degrades towards O(n). Hash tables also do not keep keys sorted, and keys must not change after insertion, which is why Python dictionary keys must be immutable.

## Trees

A **tree** is a hierarchy: one **root** node, and each node has zero or more **children**. Nodes with no children are **leaves**. The **height** is the number of nodes on the longest path from root to leaf. Folder systems and the HTML DOM are trees.

A **binary search tree (BST)** is a binary tree (at most two children per node) with an ordering rule: every key in a node's left subtree is smaller than the node's key, and every key in its right subtree is larger or equal. Searching goes left or right at each node, discarding about half of a well-shaped tree each step. Search, insert and delete all take O(h), where h is the height.

The catch is shape. Inserting keys in random order tends to give a bushy tree with height about log₂ n. Inserting keys already in sorted order gives a tree where every node has only a right child, which is really a linked list with height n. **Self-balancing trees**, such as AVL trees and red–black trees, rearrange themselves on insertion to keep the height O(log n) guaranteed. Unlike hash tables, BSTs keep keys in order, so visiting the tree **in order** (left subtree, node, right subtree) lists the keys sorted, and range queries are efficient.

A **heap** is a different binary tree: each parent is no larger than its children (a min-heap), so the smallest item is at the root, ideal for a priority queue.

## Graphs

A **graph** is a set of **vertices** (nodes) joined by **edges**. Graphs model networks: roads, web links, friendships, task dependencies. Edges can be **directed** (one-way, like a web link) or **undirected** (two-way, like a friendship), and **weighted** (carrying a number such as a distance or cost) or unweighted. A tree is a special graph: connected, with no cycles.

There are two main ways to store a graph with V vertices and E edges:

- An **adjacency matrix** is a V × V table where entry (u, v) records an edge. Checking one edge is O(1), but it uses O(V²) memory even when there are few edges.
- An **adjacency list** stores, for each vertex, a list of its neighbours. It uses O(V + E) memory and is the usual choice for **sparse** graphs (most pairs unconnected), the common case in real networks.

The **degree** of a vertex is its number of edges. In an undirected graph the degrees add up to 2E, since each edge is counted at both ends.

## Worked examples

**Example 1: Euclid's algorithm.**

```python
def gcd(a, b):
    while b != 0:
        print(f"gcd({a}, {b})")
        a, b = b, a % b
    return a

print("answer:", gcd(252, 105))
```

Output:

```
gcd(252, 105)
gcd(105, 42)
gcd(42, 21)
answer: 21
```

252 mod 105 = 42, then 105 mod 42 = 21, then 42 mod 21 = 0, so the answer is 21. Check: 252 = 21 × 12 and 105 = 21 × 5.

**Example 2: O(n²) against O(n).** Two ways to check a list for duplicates, counting the steps in the worst case (no duplicates).

```python
def has_duplicate_slow(items):
    steps = 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            steps += 1
            if items[i] == items[j]:
                return True, steps
    return False, steps

def has_duplicate_fast(items):
    steps = 0
    seen = set()
    for x in items:
        steps += 1
        if x in seen:
            return True, steps
        seen.add(x)
    return False, steps

for n in [10, 100, 1000]:
    data = list(range(n))          # no duplicates: the worst case
    print(n, has_duplicate_slow(data)[1], has_duplicate_fast(data)[1])
```

Output:

```
10 45 10
100 4950 100
1000 499500 1000
```

The slow version compares every pair: n(n − 1)/2 comparisons, so 1000 × 999 / 2 = 499,500. That is O(n²): ten times the input, about a hundred times the work. The fast version uses a hash set, does one O(1) average check per item, and is O(n), at the price of O(n) extra memory. Trading memory for time is very common.

**Example 3: a stack checks brackets.**

```python
def balanced(text):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)                 # push
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:   # pop
                return False
    return not stack

for t in ["(a[b]{c})", "(]", "((x)", "{[()()]}"]:
    print(t, balanced(t))
```

Output:

```
(a[b]{c}) True
(] False
((x) False
{[()()]} True
```

Each closing bracket must match the most recent unmatched opening bracket: the top of the stack. `(]` fails on a mismatch; `((x)` fails because one `(` is left on the stack at the end.

**Example 4: a toy hash table with chaining.** The hash function here, the sum of the character codes, is deliberately poor so that you can see a collision.

```python
class HashTable:
    def __init__(self, size=8):
        self.buckets = [[] for _ in range(size)]

    def _index(self, key):
        return sum(ord(c) for c in key) % len(self.buckets)  # toy hash function

    def put(self, key, value):
        bucket = self.buckets[self._index(key)]
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return
        bucket.append([key, value])

    def get(self, key):
        for k, v in self.buckets[self._index(key)]:
            if k == key:
                return v
        raise KeyError(key)

t = HashTable()
for name, age in [("ana", 17), ("ben", 16), ("neb", 15)]:
    t.put(name, age)
    print(name, "-> bucket", t._index(name))
print(t.get("ben"), t.get("neb"))
print(t.buckets[t._index("ben")])
```

Output:

```
ana -> bucket 0
ben -> bucket 5
neb -> bucket 5
16 15
[['ben', 16], ['neb', 15]]
```

"ben" and "neb" contain the same letters, so their code sums are both 98 + 101 + 110 = 309, and 309 mod 8 = 5. Both go to bucket 5, and the chain holds both pairs. Real hash functions also mix in character positions.

**Example 5: a binary search tree, balanced and unbalanced.**

```python
class TreeNode:
    def __init__(self, key):
        self.key, self.left, self.right = key, None, None

def insert(root, key):
    if root is None:
        return TreeNode(key)
    if key < root.key:
        root.left = insert(root.left, key)
    else:
        root.right = insert(root.right, key)
    return root

def in_order(root):
    if root is None:
        return []
    return in_order(root.left) + [root.key] + in_order(root.right)

def height(root):
    if root is None:
        return 0
    return 1 + max(height(root.left), height(root.right))

root = None
for k in [50, 30, 70, 20, 40, 60, 80]:
    root = insert(root, k)
print(in_order(root), "height", height(root))

chain = None
for k in [20, 30, 40, 50, 60, 70, 80]:
    chain = insert(chain, k)
print(in_order(chain), "height", height(chain))
```

Output:

```
[20, 30, 40, 50, 60, 70, 80] height 3
[20, 30, 40, 50, 60, 70, 80] height 7
```

Same keys, same sorted listing, very different shapes. The first order builds a perfect tree (50 at the root, 30 and 70 below, four leaves), so any search takes at most 3 comparisons. Sorted insertion builds a chain of height 7: searching for 80 takes 7 comparisons, no better than a list.

## Common mistakes

- Treating big-O as an exact running time. It describes growth; an O(n) algorithm with a large constant can be slower than an O(n²) one for small n.
- Hiding an O(n) operation inside a loop, such as `x in some_list` or `some_list.pop(0)`, and accidentally making the whole thing O(n²).
- Using a Python list as a queue instead of `collections.deque`.
- Assuming hash table lookups are O(1) in every case; that is an average that depends on a good hash function.
- Forgetting that a plain binary search tree can become unbalanced and slow on sorted input.

## Key terms

- **algorithm**: a finite, exact sequence of steps that solves every instance of a problem.
- **loop invariant**: a statement that stays true on every pass of a loop, used to prove correctness.
- **big-O notation**: an upper bound on how a cost grows with input size, ignoring constants.
- **amortised cost**: average cost per operation over a long sequence.
- **array**: items stored contiguously, allowing O(1) access by index.
- **linked list**: nodes joined by references, allowing O(1) insertion at the front.
- **stack**: last-in, first-out collection.
- **queue**: first-in, first-out collection.
- **hash table**: an array of buckets indexed by a hash of the key, giving O(1) average lookup.
- **collision**: two keys mapping to the same bucket.
- **binary search tree**: a binary tree where left descendants are smaller and right descendants larger.
- **heap**: a tree where each parent is no larger (min-heap) than its children; the basis of priority queues.
- **graph**: vertices connected by edges, which may be directed and weighted.
- **adjacency list**: a graph representation storing each vertex's neighbours.

## Check yourself

1. An algorithm takes 4n² + 100n steps. What is its big-O, and why?
Answer: O(n²): for large n the n² term dominates, and constant factors such as 4 are ignored.

2. If an O(n²) algorithm takes 2 seconds for n = 1,000, roughly how long for n = 10,000?
Answer: about 200 seconds, because ten times the input means about 10² = 100 times the work.

3. Why is reading item i of an array O(1) but of a linked list O(n)?
Answer: the array computes the address directly from i; the linked list must follow i links from the head.

4. Which structure would you use for an undo feature, and which for a printer's waiting jobs?
Answer: a stack for undo (the last action is undone first); a queue for print jobs (first come, first served).

5. What is a collision in a hash table, and name one way to handle it.
Answer: two keys hashing to the same bucket; handle it by chaining (a list per bucket) or open addressing (probing for another slot).

6. Inserting 1, 2, 3, ..., 1000 in that order into a plain binary search tree gives what height, and what search cost?
Answer: height 1000, a chain, so searching costs O(n) instead of O(log n).

7. An undirected graph has vertex degrees 3, 2, 2, 2 and 1. How many edges does it have?
Answer: the degrees sum to 10, which is 2E, so E = 5.

## Sources and further reading
- [Pat Morin, Open Data Structures](https://opendatastructures.org): chapters on array-based lists, linked lists, hash tables, binary search trees, heaps and graphs.
- [MIT OpenCourseWare](https://ocw.mit.edu): the "Introduction to Algorithms" course lectures on asymptotic notation and data structures.
- [Python documentation](https://docs.python.org/3/): the `collections.deque` and `heapq` module pages, and the tutorial section on dictionaries and sets.
- [Abelson and Sussman, Structure and Interpretation of Computer Programs, 2nd ed.](https://mitpress.mit.edu/sites/default/files/sicp/index.html): section 1.2 on orders of growth, including Euclid's algorithm.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Big O notation", "Hash table", "Binary search tree" and "Graph (abstract data type)".
