---
title: Searching, sorting and graph algorithms
subject: 0613/algorithms
order: 2
levels: [6]
sources: [open-data-structures, python-docs, wikipedia-en]
further_reading: [mit-ocw]
---
# Searching, sorting and graph algorithms

Finding things and putting them in order are among the most common jobs a computer does, and their classic algorithms teach algorithm design in general. This lesson covers linear and binary search, the main sorting algorithms and why the best of them take O(n log n) time, breadth-first and depth-first search on graphs, shortest paths with Dijkstra's algorithm, and dynamic programming, a technique for problems whose subproblems overlap. It builds on the previous lesson. Every output shown was produced by running the code.

## Linear and binary search

**Linear search** checks each item in turn until it finds the target or runs out. It works on any list, sorted or not, and takes O(n) comparisons in the worst case.

**Binary search** needs a **sorted** list, but is dramatically faster. Look at the middle item. If it is the target, stop. If the target is larger, it can only be in the right half, so discard the left half; otherwise discard the right half. Repeat on what remains. Each comparison halves the search space, so after k comparisons about n / 2ᵏ items remain, and the search ends when that reaches 1: k ≈ log₂ n. For a million items that is about 20 comparisons instead of up to a million.

Binary search is famously easy to get slightly wrong. The usual error is an off-by-one in the boundaries, which can loop forever. Python's standard library provides a tested version in the `bisect` module.

Sorting first costs O(n log n), so it pays only for many lookups; for exact-key lookups a hash table is usually better still.

## Simple sorting: selection and insertion sort

**Selection sort** finds the smallest item and swaps it to the front, then finds the smallest of the rest and swaps it to second place, and so on. It always does about n²/2 comparisons, so it is O(n²) even on sorted input.

**Insertion sort** works the way many people sort playing cards in their hand. It keeps a sorted part at the left and moves each new item left past every larger item. Its worst case (reverse-sorted input) is O(n²), but on input that is already nearly sorted it does very little work, close to O(n). Real-world libraries use it on small pieces.

A sort is **stable** if items that compare equal keep their original relative order. This matters when sorting records by one field after another. A sort is **in place** if it needs only a small, constant amount of extra memory.

## Divide and conquer: merge sort and quicksort

The fast sorting algorithms use **divide and conquer**: split the problem into smaller parts, solve each part (usually recursively), and combine the results.

**Merge sort** splits the list into two halves, sorts each half recursively, then **merges** the two sorted halves by repeatedly taking the smaller of the two front items. Merging two lists of total length n takes O(n). The halving can happen only about log₂ n times before the pieces have length 1, and each level of splitting does O(n) merging work in total, so merge sort is **O(n log n) in every case**. It is stable, but the simple version needs O(n) extra memory for merging.

**Quicksort** chooses a **pivot** item and **partitions** the list into items smaller than the pivot, equal to it, and larger than it; then it sorts the smaller and larger parts recursively. If pivots split the list roughly in half, quicksort is O(n log n) and fast in practice when it partitions in place. But if the pivot is always the smallest or largest item (say, the first item of a sorted list), each split removes only one item and the cost becomes O(n²). Choosing the pivot at random, or as the median of a few items, makes that worst case extremely unlikely.

Can any comparison-based sort do better than O(n log n)? No. A sort that learns about the order only by comparing pairs must be able to tell apart all n! possible orderings of the input, and each comparison has two outcomes, so it needs at least log₂(n!) comparisons, which grows like n log n. (Algorithms such as counting sort and radix sort beat this bound by not comparing, but they only work for special keys such as small whole numbers.)

| Algorithm | Best | Average | Worst | Extra memory | Stable? |
|---|---|---|---|---|---|
| Selection sort | O(n²) | O(n²) | O(n²) | O(1) | no (usual version) |
| Insertion sort | O(n) | O(n²) | O(n²) | O(1) | yes |
| Merge sort | O(n log n) | O(n log n) | O(n log n) | O(n) | yes |
| Quicksort | O(n log n) | O(n log n) | O(n²) | O(log n) stack | no (usual version) |

In practice, use your language's built-in sort. Python's `sorted()` and `list.sort()` use an adaptive, stable merge sort known as Timsort, named after its designer Tim Peters. It exploits runs that are already in order, so it is very fast on partly sorted real data.

## Graph search: breadth-first and depth-first

The two basic ways to explore a graph visit every reachable vertex once and differ only in their order.

**Breadth-first search (BFS)** explores in rings. Start at the source, visit all its neighbours, then all their unvisited neighbours, and so on, using a **queue** to remember which vertex to process next. Because BFS reaches vertices in order of the number of edges from the start, the first time it reaches a vertex it has found a path with the **fewest edges**. Recording each vertex's predecessor lets you rebuild the path.

**Depth-first search (DFS)** goes as deep as it can along one path before backing up and trying another. It uses a **stack**, either explicitly or through recursion. DFS does not find shortest paths, but it is the basis of many other algorithms: detecting cycles, finding connected components, and **topological sorting**, which orders tasks so that each comes after the tasks it depends on.

Both run in **O(V + E)** time on an adjacency list, since each vertex is processed once and each edge is examined a constant number of times. Both must keep a set of **visited** vertices; without it they would go round cycles forever.

## Shortest paths with weights: Dijkstra's algorithm

When edges have **weights**, such as distances or travel times, the path with the fewest edges may not be the cheapest. **Dijkstra's algorithm**, published by Edsger Dijkstra in 1959, finds the cheapest paths from one source to every vertex, provided no weight is negative.

It keeps a tentative distance for every vertex, starting at 0 for the source and infinity for the rest. Repeatedly, it takes the unfinished vertex with the **smallest** tentative distance and marks it final. It then **relaxes** each outgoing edge: if going through this vertex gives a neighbour a shorter distance than the one recorded, update it. Choosing the smallest distance each time is safe because, with no negative weights, no later route could come back cheaper.

Using a priority queue (a heap) to find the smallest distance gives a running time of O((V + E) log V). For graphs that may have negative weights, the slower **Bellman–Ford** algorithm is used instead. Route planners add refinements such as the A* algorithm, which uses an estimate of the remaining distance.

## Dynamic programming

Some recursive problems solve the same subproblems again and again. The naive recursive Fibonacci function is the standard example: computing fib(25) calls fib(23) twice, fib(22) three times, and so on, and the total number of calls grows exponentially.

**Dynamic programming (DP)** fixes this by solving each subproblem **once** and storing the answer. It applies when a problem has two properties:

- **Overlapping subproblems**: the same smaller problems come up repeatedly.
- **Optimal substructure**: the best answer to the whole can be built from best answers to the parts.

There are two styles. **Top-down memoisation** keeps the natural recursive code but saves each result in a dictionary (a **memo**) and checks it before recomputing; in Python the decorator `functools.lru_cache` (or `functools.cache`) does this for you. **Bottom-up tabulation** fills a table from the smallest subproblems upward, so that each entry only uses entries already computed.

A classic DP problem is making change with the fewest coins. Let best[x] be the fewest coins that make the amount x. Then best[0] = 0, and for each x, best[x] = 1 + the minimum of best[x − c] over every coin c ≤ x. Filling the table for amounts 0 to A with k coin types takes O(A · k) time. A **greedy** approach (always take the largest coin that fits) works for some coin systems but not all, which DP handles correctly. Other classic DP problems include longest common subsequence (behind `diff` tools), edit distance and the knapsack problem.

The hardest part of DP is choosing what the subproblem is. Write down exactly what each table entry means, as we did for best[x].

## Worked examples

**Example 1: linear against binary search on a million items.**

```python
def linear_search(items, target):
    for i, x in enumerate(items):
        if x == target:
            return i, i + 1            # position, comparisons
    return -1, len(items)

def binary_search(items, target):
    lo, hi, steps = 0, len(items) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2
        steps += 1
        if items[mid] == target:
            return mid, steps
        if items[mid] < target:
            lo = mid + 1               # target is in the right half
        else:
            hi = mid - 1               # target is in the left half
    return -1, steps

data = list(range(0, 2_000_000, 2))    # 1,000,000 sorted even numbers
for target in [1_999_998, 777_777]:
    print(target, linear_search(data, target), binary_search(data, target))
```

Output:

```
1999998 (999999, 1000000) (999999, 20)
777777 (-1, 1000000) (-1, 20)
```

Both find the last item at position 999,999, but linear search needs a million comparisons and binary search 20; log₂ 1,000,000 ≈ 19.9. For the odd number 777,777, which is absent, linear search must check everything, while binary search gives up after 20 halvings.

**Example 2: merge sort and quicksort.**

```python
def merge_sort(items):
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left, right = merge_sort(items[:mid]), merge_sort(items[mid:])
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:        # <= keeps the sort stable
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    return merged + left[i:] + right[j:]

def quicksort(items):
    if len(items) <= 1:
        return items
    pivot = items[len(items) // 2]
    smaller = [x for x in items if x < pivot]
    equal = [x for x in items if x == pivot]
    larger = [x for x in items if x > pivot]
    return quicksort(smaller) + equal + quicksort(larger)

data = [38, 27, 43, 3, 9, 82, 10, 27]
print(merge_sort(data))
print(quicksort(data))
print(sorted(data) == merge_sort(data) == quicksort(data))
```

Output:

```
[3, 9, 10, 27, 27, 38, 43, 82]
[3, 9, 10, 27, 27, 38, 43, 82]
True
```

This quicksort builds new lists for clarity, so it is not in place.

**Example 3: BFS for the fewest steps, and DFS order.**

```python
from collections import deque

graph = {
    "home": ["park", "shop"],
    "park": ["home", "school", "lake"],
    "shop": ["home", "school"],
    "school": ["park", "shop", "library"],
    "lake": ["park"],
    "library": ["school"],
}

def bfs_path(graph, start, goal):
    previous = {start: None}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node == goal:
            break
        for nb in graph[node]:
            if nb not in previous:
                previous[nb] = node
                queue.append(nb)
    path, node = [], goal
    while node is not None:
        path.append(node)
        node = previous[node]
    return path[::-1]

def dfs_order(graph, node, seen=None):
    if seen is None:
        seen = []
    seen.append(node)
    for nb in graph[node]:
        if nb not in seen:
            dfs_order(graph, nb, seen)
    return seen

print("BFS path:", bfs_path(graph, "home", "library"))
print("DFS order:", dfs_order(graph, "home"))
```

Output:

```
BFS path: ['home', 'park', 'school', 'library']
DFS order: ['home', 'park', 'school', 'shop', 'library', 'lake']
```

The shortest route has 3 edges. Another 3-edge route goes through "shop"; BFS returns the one through "park" because "park" is listed first. DFS dives from home to park to school to shop before backing up, so it visits "lake" last.

**Example 4: Dijkstra's algorithm.**

```python
import heapq

roads = {                      # travel times in minutes
    "A": {"B": 4, "C": 1},
    "B": {"D": 1},
    "C": {"B": 2, "D": 5},
    "D": {},
}

def dijkstra(graph, start):
    dist = {v: float("inf") for v in graph}
    dist[start] = 0
    heap = [(0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                       # stale entry, already improved
        for v, w in graph[u].items():
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
    return dist

print(dijkstra(roads, "A"))
```

Output:

```
{'A': 0, 'B': 3, 'C': 1, 'D': 4}
```

The direct road A→B takes 4 minutes, but A→C→B takes 1 + 2 = 3, and then B→D gives D a total of 4, better than A→C→D at 6. The path with fewest edges is not the fastest.

**Example 5: memoisation.**

```python
from functools import lru_cache

calls = 0
def fib_naive(n):
    global calls
    calls += 1
    return n if n < 2 else fib_naive(n - 1) + fib_naive(n - 2)

print(fib_naive(25), "naive calls:", calls)

@lru_cache(maxsize=None)
def fib_memo(n):
    return n if n < 2 else fib_memo(n - 1) + fib_memo(n - 2)

print(fib_memo(25), "memo calls:", fib_memo.cache_info().misses)
print(fib_memo(100))
```

Output:

```
75025 naive calls: 242785
75025 memo calls: 26
354224848179261915075
```

The naive version makes 242,785 calls; the memoised one computes fib(0) to fib(25) once each, 26 in all, and reaches fib(100) instantly.

**Example 6: fewest coins, DP against greedy.**

```python
def min_coins(coins, amount):
    best = [0] + [float("inf")] * amount     # best[x] = fewest coins for x
    for x in range(1, amount + 1):
        for c in coins:
            if c <= x and best[x - c] + 1 < best[x]:
                best[x] = best[x - c] + 1
    return best[amount] if best[amount] != float("inf") else None

def greedy_coins(coins, amount):
    count = 0
    for c in sorted(coins, reverse=True):
        count += amount // c
        amount %= c
    return count if amount == 0 else None

print(min_coins([1, 3, 4], 6), greedy_coins([1, 3, 4], 6))
print(min_coins([1, 2, 5], 11), greedy_coins([1, 2, 5], 11))
print(min_coins([5, 10], 3))
```

Output:

```
2 3
3 3
None
```

With coins 1, 3 and 4, greedy takes 4 + 1 + 1 (three coins) but 3 + 3 needs only two. With 1, 2 and 5, both find 5 + 5 + 1. Amount 3 cannot be made from 5s and 10s at all.

## Common mistakes

- Running binary search on unsorted data, or getting the boundary updates wrong so that it loops forever.
- Assuming quicksort is always O(n log n); a bad pivot rule on sorted input makes it O(n²).
- Forgetting the visited set in BFS or DFS, so the search circles forever.
- Using BFS to find the cheapest route in a weighted graph; it minimises the number of edges, not the total weight.
- Running Dijkstra's algorithm on a graph with negative weights.
- Trusting a greedy rule without proof; it fails for many problems, including some coin systems.

## Key terms

- **linear search**: checking items one by one; O(n).
- **binary search**: repeatedly halving a sorted range; O(log n).
- **stable sort**: a sort that keeps equal items in their original order.
- **divide and conquer**: solving a problem by splitting it, solving the parts and combining.
- **merge sort**: divide-and-conquer sort that merges sorted halves; O(n log n) always.
- **quicksort**: divide-and-conquer sort that partitions around a pivot; O(n log n) on average.
- **breadth-first search**: graph search in order of distance, using a queue; finds fewest-edge paths.
- **depth-first search**: graph search that goes deep first, using a stack or recursion.
- **Dijkstra's algorithm**: finds cheapest paths from one source when no weights are negative.
- **dynamic programming**: solving overlapping subproblems once each and storing the results.
- **memoisation**: caching the results of function calls to avoid recomputing them.
- **greedy algorithm**: making the locally best choice at each step without reconsidering.

## Check yourself

1. At most how many comparisons does binary search need on a sorted list of 1,024 items?
Answer: 11, since 1,024 = 2¹⁰ and the range of possible positions can be halved 10 times before one remains, plus one final check (log₂ n + 1).

2. What is the worst case of quicksort, and how is it usually avoided?
Answer: O(n²), when pivots keep splitting off only one item; avoided by choosing pivots randomly or by median of several items.

3. Why can no comparison sort have a worst case better than O(n log n)?
Answer: it must distinguish all n! orderings using yes/no comparisons, needing at least log₂(n!) comparisons, which grows like n log n.

4. Which search, BFS or DFS, finds the route with fewest edges, and which data structure does it use?
Answer: BFS, using a queue.

5. In Example 4, if the road C→B took 5 minutes instead of 2, what would the distances to B and D be?
Answer: B = 4 (directly from A) and D = 5 (A→B→D = 4 + 1, beating A→C→D = 6).

6. Using best[x] for the coins 1, 3 and 4, what is best[7]?
Answer: 2 (3 + 4). best[7] = 1 + min(best[6], best[4], best[3]) = 1 + min(2, 1, 1) = 2.

## Sources and further reading
- [Pat Morin, Open Data Structures](https://opendatastructures.org): the chapters on sorting algorithms and on graphs (breadth-first and depth-first search).
- [MIT OpenCourseWare](https://ocw.mit.edu): the "Introduction to Algorithms" course units on sorting, graph search, shortest paths and dynamic programming.
- [Python documentation](https://docs.python.org/3/): the `bisect`, `heapq` and `functools` module pages, and the "Sorting Techniques" how-to.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Binary search", "Merge sort", "Quicksort", "Dijkstra's algorithm" and "Dynamic programming".
