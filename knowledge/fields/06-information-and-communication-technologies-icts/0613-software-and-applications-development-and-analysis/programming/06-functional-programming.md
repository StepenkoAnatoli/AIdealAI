---
title: Functional programming
subject: 0613/programming
order: 6
levels: [6]
sources: [python-docs, mdn, wikipedia-en]
further_reading: [sicp, think-python-2e]
---
# Functional programming

Functional programming builds programs mostly out of functions that take values and return new values without changing anything along the way. It grew out of mathematics, in particular Alonzo Church's lambda calculus from the 1930s, and out of the Lisp family of languages that began with John McCarthy's work in the late 1950s. Languages such as Haskell, OCaml, Clojure, F# and Elixir are built around it, and its main ideas are now everyday tools in Python, JavaScript, Java, C#, Kotlin and Rust. This lesson explains pure functions, immutability, higher-order functions, `map`, `filter` and `reduce`, closures and recursion, with examples in Python and JavaScript, and where the style helps and where it does not.

## Pure functions and side effects

A function is **pure** when two things are true:

1. Its result depends only on its arguments: the same arguments always give the same value.
2. It has no **side effects**: it does not change outside variables or its arguments, print, write files, read the clock or use the network.

`def area(w, h): return w * h` is pure; a function that appends to a global list, reads `input()` or returns `random.random()` is not.

Pure functions have useful properties:

- **Easy to test.** Give an input, compare the output; no hidden state to set up.
- **Easy to reason about.** A call can be replaced by its result without changing the program's meaning (**referential transparency**): if `area(3, 4)` is 12, you may write 12 wherever it appears.
- **Safe to cache.** The answer never changes for the same input, so it can be stored and reused (**memoization**).
- **Safe to run in parallel.** Pure functions cannot interfere through shared data.

Real programs must have effects; a program that never prints, saves or sends anything is useless. The functional approach pushes effects to the edges: a large "functional core" of pure functions computes decisions, and a thin "imperative shell" reads input, calls the core and performs the resulting actions.

## Immutability

An **immutable** value cannot be changed after it is created. To "change" it, you build a new value with the difference. In Python, numbers, strings, tuples and `frozenset`s are immutable, while lists, dictionaries and sets are mutable. In JavaScript, primitive values such as numbers and strings are immutable, but objects and arrays are mutable unless you freeze them.

Why prefer immutable data?

- **No action at a distance.** If two parts of a program share a list and one appends to it, the other sees the change by surprise. Sharing immutable data is always safe.
- **History for free.** If each update creates a new version, old versions survive, which makes undo and "before and after" comparisons simple.
- **Fewer concurrency bugs.** Threads that only read shared data never race.

A common confusion in JavaScript: `const` does **not** make a value immutable. `const list = [1, 2]` stops you assigning a different array to `list`, but `list.push(3)` still works. `Object.freeze` makes an object shallowly immutable: changes are silently ignored in ordinary scripts and throw a `TypeError` in strict mode (always on in modules and classes), but objects nested inside it can still change unless frozen too.

Copying large structures on every change sounds slow, so functional languages use **persistent data structures**, which share most of their parts between versions; a new version of a million-item collection may need only a handful of new nodes.

## Functions as values and higher-order functions

In both Python and JavaScript, functions are **first-class values**: you can store them in variables, put them in lists, pass them as arguments and return them from other functions.

A **higher-order function** is one that takes a function as an argument or returns one. You have probably used some already:

- Python's `sorted(words, key=len)` takes the function `len` and uses it to decide the order.
- JavaScript's `button.addEventListener("click", handler)` takes a function to call later.

Short anonymous functions are written with `lambda` in Python (`lambda x: x * 2`, a single expression only) and as arrow functions in JavaScript (`x => x * 2`).

Higher-order functions separate *what to do to each item* from *how to walk through a collection*: the walking is written once, and each caller supplies only the piece that differs.

**Function composition** is another higher-order idea: from functions `f` and `g`, build a new function that applies `g` then `f`. In mathematics this is written `f ∘ g`, so `(f ∘ g)(x) = f(g(x))`. Pipelines of small composed functions are typical of the style.

## Map, filter and reduce

Three higher-order functions cover a large share of everyday loops:

| Operation | What it does | Input to output |
|---|---|---|
| `map(f, items)` | applies `f` to every item | n items in, n items out |
| `filter(pred, items)` | keeps items for which `pred` returns true | n items in, at most n out |
| `reduce(f, items, start)` | combines all items into one value with `f` | n items in, 1 value out |

`reduce` works by carrying an **accumulator**. It starts at `start`, and for each item computes `acc = f(acc, item)`. With `f` as addition and start 0, it sums; with `f` as "keep the larger" it finds the maximum.

In Python, `map` and `filter` are built in and return lazy iterators (values produced only when asked for), while `reduce` lives in `functools`. Python programmers usually prefer **comprehensions**, such as `[p * 2 for p in prices if p > 5]`, which combine a map and a filter, and built-in reductions: `sum`, `min`, `max`, `any`, `all`.

In JavaScript, arrays have `map`, `filter` and `reduce` methods that return new values, so calls chain neatly: `orders.filter(...).map(...).reduce(...)`. Older methods such as `sort` and `reverse` change the array in place; newer versions add copying versions such as `toSorted`.

## Closures

A function defined inside another function can use the outer function's variables, and if it is returned and called later, it still remembers them after the outer function has finished. The inner function together with the variables it captured is a **closure**. Closures give private state without classes (a `make_counter` function can return a `step` function that increments a hidden counter), and they power many higher-order tools: `make_multiplier(3)` returns a function that "remembers" the 3.

Two details trip people up:

- In Python, an inner function can read an outer variable freely, but to *assign* to it, it must declare it `nonlocal`. Without that, Python treats the name as a new local variable.
- Closures capture **variables**, not values at the moment of creation. In JavaScript, a loop using `var` has a single variable shared by every iteration, so functions created in the loop all see its final value. `let` creates a fresh variable for each iteration, which is usually what you want. Python behaves like the `var` case: `[lambda: i for i in range(3)]` gives three functions that all return 2.

A closure that changes captured state, like the counter, is not pure; keeping closures side-effect free is still your choice.

## Recursion instead of loops

Pure functional languages often have no loop statements at all; repetition is done with **recursion**, a function calling itself on a smaller problem until it reaches a **base case**. Recursion is especially natural for data that is itself recursive: nested lists, trees, folders inside folders, expressions inside expressions.

Every recursive call adds a **frame** to the call stack. Many functional languages perform **tail-call optimisation**: when the recursive call is the last thing a function does, the current frame is reused, so the recursion runs in constant stack space like a loop. Scheme's standard requires this. CPython does not do it, and it stops runaway recursion at a configurable limit, 1,000 frames by default, raising `RecursionError`. JavaScript's 2015 standard specified proper tail calls, but in practice only Safari's engine implements them, so Node.js and Chrome do not. The practical lesson: in Python and JavaScript, use recursion where the depth is modest (a tree a few dozen levels deep), and loops or library functions for long sequences.

Naive recursion can also be slow when it solves the same subproblem many times, as in Fibonacci numbers, where `fib(n - 1)` and `fib(n - 2)` overlap and the number of calls grows exponentially. Because `fib` is pure, memoization fixes this: Python's `functools.lru_cache` stores each answer the first time it is computed.

## Where the functional style fits

Functional ideas shine in data transformation (reports, pipelines, compilers), in user interfaces computed from state (the model behind React), and in concurrent and distributed systems; big-data tools such as Apache Spark are built around map, filter and reduce-like operations. They fit less well where speed depends on changing large arrays in place, as in numerical simulations, and long chains of one-liners can be harder to read than a plain loop. Most programmers mix styles: objects for things with identity and rules, pure functions for calculations, loops where they are clearest.

## Worked examples

**Example 1: the same calculation three ways (Python).** Add a 17% tax to every price of at least 5, and total the results.

```python
from functools import reduce

prices = [12.50, 3.99, 40.00, 7.25, 19.99]

# imperative style
total = 0
for p in prices:
    if p >= 5:
        total += p * 1.17
print(round(total, 2))

# functional style: filter, map, reduce
with_vat = map(lambda p: p * 1.17, filter(lambda p: p >= 5, prices))
print(round(reduce(lambda acc, x: acc + x, with_vat, 0), 2))

# the same with a comprehension and sum
print(round(sum(p * 1.17 for p in prices if p >= 5), 2))
```

Output:

```
93.3
93.3
93.3
```

Check: the prices of at least 5 are 12.50, 40.00, 7.25 and 19.99, which add to 79.74. Then 79.74 × 1.17 = 93.2958, which rounds to 93.30 and prints as 93.3. Most Python programmers would write the third version.

**Example 2: map, filter and reduce on records (JavaScript, Node.js).**

```javascript
const orders = [
  { id: 1, customer: "Ana", total: 30, paid: true },
  { id: 2, customer: "Ben", total: 55, paid: false },
  { id: 3, customer: "Ana", total: 20, paid: true },
  { id: 4, customer: "Chen", total: 45, paid: true },
];

const paidTotals = orders.filter(o => o.paid).map(o => o.total);
console.log(paidTotals);

const revenue = paidTotals.reduce((sum, t) => sum + t, 0);
console.log(revenue);

const byCustomer = orders.reduce((acc, o) => ({
  ...acc,
  [o.customer]: (acc[o.customer] ?? 0) + o.total,
}), {});
console.log(byCustomer);

console.log(orders.length);  // the original array is unchanged
```

Output:

```
[ 30, 20, 45 ]
95
{ Ana: 50, Ben: 55, Chen: 45 }
4
```

`filter` drops Ben's unpaid order, `map` keeps only the totals, and `reduce` sums 30 + 20 + 45 = 95. The second `reduce` builds a new object at each step with the spread syntax `...acc`, adding each order to that customer's running sum (`?? 0` supplies 0 the first time a name appears), so Ana gets 30 + 20 = 50. This grouping counts all orders, paid or not. Copying the object at every step is fine for small data; for very large inputs, mutating one object inside the reduction is faster.

**Example 3: closures and composition (Python).**

```python
def make_counter():
    count = 0
    def step():
        nonlocal count
        count += 1
        return count
    return step

a = make_counter()
b = make_counter()
print(a(), a(), a())
print(b())

def make_multiplier(n):
    return lambda x: x * n

double, triple = make_multiplier(2), make_multiplier(3)
print(double(7), triple(7))

def compose(f, g):
    return lambda x: f(g(x))

inc_then_double = compose(double, lambda x: x + 1)
print(inc_then_double(4))
```

Output:

```
1 2 3
1
14 21
10
```

Each call to `make_counter` creates a fresh `count`, so `a` and `b` count independently. `double` and `triple` are closures over different values of `n`. `compose(double, inc)` applies the increment first: 4 + 1 = 5, then 5 × 2 = 10.

**Example 4: immutability and the closure trap (JavaScript).**

```javascript
const settings = Object.freeze({ theme: "dark", fontSize: 14 });
const bigger = { ...settings, fontSize: 18 };   // a new object, not a change
console.log(settings.fontSize, bigger.fontSize);

const list = [3, 1, 2];
const sorted = [...list].sort((a, b) => a - b);  // copy first: sort() changes its array
console.log(list, sorted);

const fns = [];
for (var i = 0; i < 3; i++) fns.push(() => i);
console.log(fns.map(f => f()));

const fns2 = [];
for (let j = 0; j < 3; j++) fns2.push(() => j);
console.log(fns2.map(f => f()));
```

Output:

```
14 18
[ 3, 1, 2 ] [ 1, 2, 3 ]
[ 3, 3, 3 ]
[ 0, 1, 2 ]
```

The frozen settings keep 14; the update makes a new object. Copying with `[...list]` before sorting keeps the original order. With `var`, all three functions share one `i`, which is 3 when the loop ends; with `let`, each iteration has its own `j`.

**Example 5: recursion, memoization and the stack limit (Python).**

```python
from functools import lru_cache
import sys

def deep_sum(item):
    """Add up all numbers in a list that may contain lists."""
    if isinstance(item, (int, float)):
        return item                                  # base case
    return sum(deep_sum(x) for x in item)            # recursive case

print(deep_sum([1, [2, 3], [[4], 5], []]))

@lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

print(fib(10), fib(80))
print(sys.getrecursionlimit())

def count_down(n):
    return 0 if n == 0 else count_down(n - 1)

try:
    count_down(5000)
except RecursionError as e:
    print("RecursionError:", e)
```

Output (from Python 3.13; older versions add "in comparison" to the last message):

```
15
55 23416728348467685
1000
RecursionError: maximum recursion depth exceeded
```

`deep_sum` gives 1 + 2 + 3 + 4 + 5 = 15; the empty list contributes 0. With the cache, `fib(80)` needs only 81 distinct calculations; without it, the number of calls would be astronomically large (well over 10^16). `count_down(5000)` is a tail call, but CPython does not optimise tail calls, so it hits the 1,000-frame limit.

## Common mistakes

- Thinking `const` in JavaScript makes an object or array unchangeable; it only prevents reassigning the variable.
- Being surprised that JavaScript's `sort()` or Python's `list.sort()` changed the original; use a copy, `sorted()` or `toSorted()`.
- Using `map` purely for side effects such as printing. Use a plain loop when the point is the effect, not a new list.
- Forgetting `reduce`'s starting value. In JavaScript, `[].reduce((a, b) => a + b)` throws a `TypeError`; with a start value of 0 it returns 0.
- Expecting closures created in a loop to remember each loop value, when they share one variable.
- Recursing over long inputs in Python or JavaScript and hitting the stack limit.
- Packing a whole algorithm into one unreadable chain of lambdas instead of naming small functions.

## Key terms

- **pure function**: a function whose output depends only on its inputs and which has no side effects.
- **side effect**: any observable change a function makes outside returning a value, such as printing or modifying shared data.
- **referential transparency**: the property that a call can be replaced by its result without changing the program.
- **immutable**: impossible to change after creation.
- **persistent data structure**: an immutable structure where new versions share most of their parts with old ones.
- **first-class function**: a function that can be stored, passed and returned like any other value.
- **higher-order function**: a function that takes or returns another function.
- **map / filter / reduce**: transform every item / keep matching items / combine all items into one value.
- **accumulator**: the running value carried through a reduction.
- **closure**: a function together with the variables from its surrounding scope that it captured.
- **composition**: combining functions so the output of one is the input of the next.
- **tail call**: a call that is the last action of a function, which some languages run without growing the stack.
- **memoization**: caching a pure function's results so repeated calls are instant.

## Check yourself

1. Is `def greet(name): print("Hi", name)` a pure function? Why?
Answer: no; printing is a side effect, and the function returns `None` rather than computing a value from its input.

2. What does `list(map(lambda x: x * x, filter(lambda x: x % 2 == 1, range(6))))` produce?
Answer: `[1, 9, 25]`, the squares of the odd numbers 1, 3 and 5.

3. What does `[5, 2, 8].reduce((m, x) => Math.max(m, x), -Infinity)` return in JavaScript?
Answer: 8, the largest value.

4. Why might two parts of a program sharing one mutable list lead to bugs?
Answer: a change made by one part is silently seen by the other, which may not expect it; with immutable data, sharing cannot cause such surprises.

5. In Example 3, what would `a()` return if called once more?
Answer: 4, because `a`'s captured `count` is already 3 and is not shared with `b`.

6. Why does memoization only make sense for pure functions?
Answer: reusing a cached result is only correct if the function always returns the same value for the same arguments and has no effects that must happen on every call.

7. Why is a recursive loop over a million items a bad idea in Python?
Answer: each call adds a stack frame and CPython has no tail-call optimisation, so the default 1,000-frame limit is exceeded and `RecursionError` is raised.

## Sources and further reading
- [Python documentation](https://docs.python.org/3/): the "Functional Programming HOWTO" and the `functools` module.
- [MDN Web Docs](https://developer.mozilla.org): the JavaScript guide pages on closures and arrow functions, and the reference pages for `Array.prototype.map`, `filter`, `reduce` and `Object.freeze`.
- [Abelson and Sussman, Structure and Interpretation of Computer Programs, 2nd ed.](https://mitpress.mit.edu/sites/default/files/sicp/index.html): chapters 1 and 2 on procedures as values, higher-order procedures and recursive processes.
- [Allen Downey, Think Python 2e](https://greenteapress.com/wp/think-python-2e/): chapters 5, 6 and 19 on recursion, fruitful functions and functional "goodies" such as comprehensions.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Functional programming", "Closure (computer programming)", "Tail call" and "Persistent data structure".
