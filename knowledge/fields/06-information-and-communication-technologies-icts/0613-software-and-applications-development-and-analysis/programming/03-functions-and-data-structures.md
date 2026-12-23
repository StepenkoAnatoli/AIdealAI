---
title: Functions and data structures
subject: 0613/programming
order: 3
levels: [3, 6]
sources: [python-docs, wikipedia-en]
further_reading: [think-python-2e, sicp, mit-ocw]
---
# Functions and data structures

Once you can store values and control which lines run, the next step is organising a program so that it stays understandable as it grows. Two tools do most of that work. **Functions** let you name a piece of behaviour and reuse it, and **data structures** let you group many values into one meaningful whole, such as a list of marks or a table of word counts. This lesson covers defining and calling functions, scope, recursion, Python's built-in lists, tuples, dictionaries and sets, and finally classes and objects, which bundle data together with the functions that act on it. Examples use Python 3, but the ideas exist in nearly all modern languages.

## Defining and calling functions

A **function** is a named block of code that takes some inputs, does some work, and usually gives back a result. You have already used built-in functions such as `print`, `len` and `int`. You define your own with `def`:

```python
def bmi(weight_kg, height_m):
    """Return body mass index rounded to one decimal place."""
    return round(weight_kg / height_m ** 2, 1)
```

The names in brackets in the definition, `weight_kg` and `height_m`, are **parameters**. The values you pass when you **call** the function, as in `bmi(70, 1.75)`, are **arguments**. When the call happens, each parameter is tied to its argument, the body runs, and the `return` statement ends the function and hands a value back to the caller. The text in triple quotes right under the `def` line is a **docstring**, a description that tools and `help()` can show.

Why bother? Functions give you:

- **Reuse**: write the formula once, call it many times.
- **Abstraction**: the caller only needs to know *what* `bmi` does, not *how*. You can later change the inside without changing every caller.
- **Testing**: a small function with clear inputs and outputs is easy to check.
- **Readability**: a well-named function call reads like a sentence.

Python offers flexible arguments. A parameter can have a **default value**, as in `def greet(name, greeting="Hello")`, so the caller may leave it out. Arguments can be passed by position or by name (**keyword arguments**, such as `greet("Noa", greeting="Shalom")`), which makes calls with many arguments clearer.

An important difference: `print` *shows* a value, `return` *gives it back*. A function with no `return` statement returns the special value `None`. Beginners often print a result inside a function and then wonder why they cannot use it in a calculation.

## Scope: where names live

Variables created inside a function are **local**: they exist only while that call is running and cannot be seen from outside. Each call gets fresh local variables. Variables created at the top level of a file are **global** and can be read inside functions. If you assign to a name inside a function, Python treats it as local to that function, even if a global variable has the same name.

The good habit is to pass everything a function needs in as arguments and get everything out through `return`. A function that only depends on its arguments and changes nothing outside itself is called a **pure function**. Pure functions are easy to test and reason about, because the same inputs always give the same output. Not every function can be pure (printing changes the world), but keeping most logic pure is a strong design habit.

## Recursion

A function can call itself. This is **recursion**, and it fits problems that contain smaller copies of themselves. The factorial of n, written n!, is n × (n − 1) × … × 1, with 0! defined as 1. Notice that n! = n × (n − 1)!, which is a smaller factorial inside a bigger one.

Every recursive function needs two parts:

1. A **base case** that is answered directly, without recursion (here, 0! = 1).
2. A **recursive case** that calls the function on a *smaller* problem and builds the answer from it.

If there is no base case, or the problem does not get smaller, the calls never stop. Python protects itself with a limit on the depth of calls (by default about a thousand) and raises a `RecursionError` when it is exceeded.

How does the computer keep track? Each call gets its own **stack frame**, a record holding its local variables and where to return to. The frames pile up on the **call stack** as calls go deeper and are removed as each one returns. For `factorial(3)` the stack grows to `factorial(3)` → `factorial(2)` → `factorial(1)` → `factorial(0)`, then the answers flow back up: 1, 1, 2, 6.

Recursion is natural for nested structures such as folders inside folders, family trees and the branching data structures in the algorithms lessons. Any recursion can be rewritten as a loop, and sometimes the loop is faster or avoids the depth limit. The naive recursive Fibonacci function, which recomputes the same values again and again, is a famous warning; the algorithms lessons fix it with memoisation.

## Lists and tuples: ordered collections

A **list** holds a sequence of values in order, written in square brackets: `marks = [72, 85, 90, 64]`. Lists are the workhorse of Python programs.

- **Indexing** starts at 0: `marks[0]` is the first item and `marks[3]` the fourth. Negative indexes count from the end: `marks[-1]` is the last item.
- **Slicing** takes a part: `marks[1:3]` gives the items at indexes 1 and 2 (the end index is not included, just like `range`).
- Lists are **mutable**: `marks.append(78)` adds to the end, `marks[0] = 70` replaces an item, `marks.sort()` sorts in place, `marks.pop()` removes and returns the last item.
- `len(marks)` gives the length, and `for m in marks:` visits each item.

A **list comprehension** builds a new list from an old one in a single line: `[n * n for n in range(1, 6)]` gives the first five square numbers, and adding `if` filters items. Comprehensions are compact, but if one becomes hard to read, a normal loop is better.

A **tuple** is like a list but **immutable**, written with round brackets: `point = (3, 4)`. Use tuples for small fixed groups whose positions have meaning, such as coordinates or a (name, score) pair. Tuples can be **unpacked**: `x, y = point`.

## Dictionaries and sets: finding things by key

A **dictionary** (`dict`) stores **key–value pairs**, written in curly braces: `ages = {"Avi": 17, "Lea": 16}`. You look a value up by its key, `ages["Lea"]`, rather than by position. Think of a real dictionary, where you find a definition by its word. Keys must be immutable values such as strings, numbers or tuples; values can be anything.

- `ages["Omar"] = 18` adds or updates an entry.
- `"Avi" in ages` checks whether a key exists.
- `ages["Zoe"]` raises a `KeyError` if the key is missing, while `ages.get("Zoe", 0)` returns a default instead.
- `ages.items()` gives the (key, value) pairs for looping.

Dictionaries are very fast at lookup, even with millions of entries, because they are built on a **hash table** (explained in the algorithms lessons). Since Python 3.7 they also remember the order in which keys were inserted.

A **set** holds unique values with no order: `{"python", "code", "python"}` has only two members. Sets make it quick to remove duplicates and to test membership, and they support the mathematical operations union (`|`), intersection (`&`) and difference (`-`).

Real data is usually **nested**: a list of dictionaries, a dictionary whose values are lists, and so on. A student record might be `{"name": "Omar", "marks": [80, 92], "address": {"city": "Haifa"}}`. Choosing a good shape for your data often matters more than clever code.

| Structure | Ordered? | Mutable? | Duplicates? | Look up by |
|---|---|---|---|---|
| list | yes | yes | yes | position |
| tuple | yes | no | yes | position |
| dict | insertion order | yes | keys unique | key |
| set | no | yes | no | membership only |

## Classes and objects

As programs grow you find data and functions that belong together. A bank account has an owner and a balance, and operations such as deposit and withdraw that must keep the balance valid. **Object-oriented programming (OOP)** bundles these into **objects**.

A **class** is a blueprint; an **object** (or **instance**) is one thing built from it. You can make many accounts from one `BankAccount` class, each with its own owner and balance.

- The data stored in an object are its **attributes**, reached with a dot: `account.balance`.
- The functions defined inside a class are **methods**, called with a dot: `account.deposit(50)`.
- The special method `__init__` runs when an object is created and sets up its attributes.
- Every method's first parameter, by convention named `self`, is the object the method was called on.

Three ideas make OOP useful:

- **Encapsulation**: the object guards its own data. If all changes go through `deposit` and `withdraw`, those methods can refuse invalid changes, such as a negative deposit.
- **Inheritance**: a class can be based on another, reusing and extending it. A `Rectangle` and a `Circle` can both inherit from `Shape`.
- **Polymorphism**: different classes can offer methods with the same name, so code can call `shape.area()` without caring which shape it has. Each class supplies its own version.

OOP is one style among several. **Functional programming**, which builds programs mainly from pure functions, and plain **procedural** code with functions and data structures are also widely used, and Python supports all three. Use classes when you have data with rules attached, not for everything.

## Worked examples

**Example 1: parameters, defaults and return.**

```python
def bmi(weight_kg, height_m):
    """Return body mass index rounded to one decimal place."""
    return round(weight_kg / height_m ** 2, 1)

def greet(name, greeting="Hello"):
    return f"{greeting}, {name}!"

print(bmi(70, 1.75))
print(greet("Noa"))
print(greet("Noa", greeting="Shalom"))
result = print("printed, not returned")
print(result)
```

Output:

```
22.9
Hello, Noa!
Shalom, Noa!
printed, not returned
None
```

Check: 1.75² = 3.0625, and 70 / 3.0625 ≈ 22.857, which rounds to 22.9. The last two lines show that `print` returns `None`.

**Example 2: recursion.**

```python
def factorial(n):
    if n == 0:          # base case
        return 1
    return n * factorial(n - 1)   # recursive case

def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

print(factorial(5))
print([fib(i) for i in range(10)])
```

Output:

```
120
[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
```

5! = 5 × 4 × 3 × 2 × 1 = 120. Each Fibonacci number is the sum of the two before it.

**Example 3: recursion on nested data.** Add up all the file sizes in a folder that contains sub-folders, represented as nested lists.

```python
def total_size(item):
    """Sum all numbers in a nested list, at any depth."""
    if isinstance(item, list):
        return sum(total_size(part) for part in item)
    return item

folder = [120, [30, 45, [5, 5]], 300, []]
print(total_size(folder))
```

Output:

```
505
```

The base case is a plain number. A list is handled by adding up the totals of its parts, whatever their depth: 120 + (30 + 45 + (5 + 5)) + 300 + 0 = 505. A loop alone would struggle here because you do not know how deep the nesting goes.

**Example 4: lists, slicing and comprehensions.**

```python
marks = [72, 85, 90, 64]
marks.append(78)
marks.sort()
print(marks)
print(marks[0], marks[-1], marks[1:3], len(marks))
squares = [n * n for n in range(1, 6)]
evens = [n for n in marks if n % 2 == 0]
print(squares, evens)
```

Output:

```
[64, 72, 78, 85, 90]
64 90 [72, 78] 5
[1, 4, 9, 16, 25] [64, 72, 78, 90]
```

**Example 5: counting words with a dictionary.**

```python
text = "the cat sat on the mat the end"
counts = {}
for word in text.split():
    counts[word] = counts.get(word, 0) + 1
print(counts)
print(counts["the"], "mat" in counts, "dog" in counts)
for word, n in sorted(counts.items(), key=lambda pair: pair[1], reverse=True)[:2]:
    print(word, n)
```

Output:

```
{'the': 3, 'cat': 1, 'sat': 1, 'on': 1, 'mat': 1, 'end': 1}
3 True False
the 3
cat 1
```

`get(word, 0)` returns 0 the first time a word is seen. The `sorted` call orders the pairs by count, highest first; `lambda pair: pair[1]` is a tiny unnamed function that picks out the count. Among the words seen once, "cat" comes first because Python's sort is **stable**: items that compare equal keep their original order.

**Example 6: a class with encapsulation.**

```python
class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance += amount

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount

    def __repr__(self):
        return f"BankAccount({self.owner!r}, {self.balance})"

a = BankAccount("Avi", 100)
b = BankAccount("Lea")
a.deposit(50)
a.withdraw(30)
b.deposit(20)
print(a, b)
try:
    b.withdraw(500)
except ValueError as err:
    print("refused:", err)
```

Output:

```
BankAccount('Avi', 120) BankAccount('Lea', 20)
refused: insufficient funds
```

Avi: 100 + 50 − 30 = 120. Lea starts at the default 0 and deposits 20. The two objects share the class's methods but each has its own balance. `__repr__` controls how an object is shown when printed.

**Example 7: inheritance and polymorphism.**

```python
class Shape:
    def area(self):
        raise NotImplementedError

class Rectangle(Shape):
    def __init__(self, w, h):
        self.w, self.h = w, h
    def area(self):
        return self.w * self.h

class Circle(Shape):
    def __init__(self, r):
        self.r = r
    def area(self):
        return round(3.14159 * self.r ** 2, 2)

shapes = [Rectangle(3, 4), Circle(1), Rectangle(2, 2.5)]
for s in shapes:
    print(type(s).__name__, s.area())
print("total", sum(s.area() for s in shapes))
```

Output:

```
Rectangle 12
Circle 3.14
Rectangle 5.0
total 20.14
```

The loop calls `area()` without checking the type; each class answers in its own way. 12 + 3.14 + 5.0 = 20.14. (Real code would use `math.pi`.)

## Common mistakes

- Printing a result inside a function instead of returning it, then getting `None` when you try to use it.
- Forgetting the base case, or a recursive case that does not shrink the problem, leading to `RecursionError`.
- Using a mutable default argument such as `def add(item, basket=[])`. The default list is created once and shared between calls, so items pile up. Use `basket=None` and create a new list inside the function.
- Off-by-one errors with indexes: the last item of a list of length n is at index n − 1.
- Changing a list while looping over it, which skips items. Loop over a copy or build a new list.
- Reading a missing dictionary key with `d[key]` and getting `KeyError`; use `in` or `get` when the key may be absent.
- Forgetting `self` as the first parameter of a method, or forgetting `self.` when using an attribute.

## Key terms

- **function**: a named, reusable block of code that takes arguments and can return a value.
- **parameter / argument**: the name in a function's definition / the value passed in a call.
- **return value**: the value a function hands back to its caller.
- **scope**: the region of a program where a name can be used.
- **pure function**: a function whose result depends only on its arguments and which changes nothing outside itself.
- **recursion**: a function calling itself on a smaller version of the problem.
- **base case**: the simplest case, answered without recursion.
- **call stack**: the pile of active function calls, one frame per call.
- **list**: an ordered, mutable sequence.
- **tuple**: an ordered, immutable sequence.
- **dictionary**: a mapping from unique keys to values.
- **set**: an unordered collection of unique values.
- **class**: a blueprint that defines attributes and methods.
- **object (instance)**: one value built from a class.
- **method**: a function defined inside a class and called on an object.
- **inheritance**: defining a class based on another class.
- **polymorphism**: different types responding to the same method call in their own way.

## Check yourself

1. What is the difference between a parameter and an argument?
Answer: a parameter is the name in the function definition; an argument is the actual value passed when the function is called.

2. What does a Python function return if it has no `return` statement?
Answer: `None`.

3. What two parts must every recursive function have?
Answer: a base case answered directly, and a recursive case that calls the function on a smaller problem.

4. Given `nums = [5, 8, 13, 21, 34]`, what are `nums[-2]` and `nums[1:4]`?
Answer: 21 and `[8, 13, 21]`.

5. When would you choose a dictionary over a list?
Answer: when you want to find values by a meaningful key (such as a name or ID) rather than by position.

6. What does `len({1, 2, 2, 3, 3, 3})` give, and why?
Answer: 3, because a set keeps only one copy of each value.

7. In the `BankAccount` example, why is it better to change the balance with `withdraw` than by assigning `a.balance = -500` directly?
Answer: the method can check the rule (no overdraft) and refuse invalid changes; direct assignment skips the check. That is encapsulation.

8. Explain polymorphism using the shapes example.
Answer: `Rectangle` and `Circle` both have an `area` method, so the same code `s.area()` works on either, and each class computes the area in its own way.

## Sources and further reading
- [Python documentation](https://docs.python.org/3/): the tutorial sections "Defining Functions", "Data Structures" and "Classes".
- [Allen Downey, Think Python 2e](https://greenteapress.com/wp/think-python-2e/): chapters 3, 6, 10, 11, 12 and 15 to 17 on functions, recursion, lists, dictionaries, tuples, and classes and objects.
- [Abelson and Sussman, Structure and Interpretation of Computer Programs, 2nd ed.](https://mitpress.mit.edu/sites/default/files/sicp/index.html): chapter 1 for a deeper look at procedures, recursion and abstraction.
- [MIT OpenCourseWare](https://ocw.mit.edu): the introductory computer science and programming in Python course, lectures on functions, recursion, dictionaries and object-oriented programming.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Recursion (computer science)", "Associative array" and "Object-oriented programming".
