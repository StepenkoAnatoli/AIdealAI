---
title: Variables, types and control flow
subject: 0613/programming
order: 2
levels: [2, 3, 6]
sources: [python-docs, wikipedia-en]
further_reading: [think-python-2e, mit-ocw]
---
# Variables, types and control flow

Every program, however large, is built from a few simple ideas: storing values under names, knowing what kind of value each one is, and deciding which instructions run next. This lesson teaches those ideas using Python, a language that is popular in schools, universities, science and industry because its code is short and readable. You will learn what variables and types are, how expressions are worked out, how `if` statements make decisions, and how `for` and `while` loops repeat work. These ideas carry over almost unchanged to JavaScript, Java, C and nearly every other language; only the spelling differs.

## Running Python and your first statements

You can run Python in two ways. In **interactive mode** (type `python3` in a terminal, or use an online notebook) you type one line and see the result straight away, which is ideal for experiments. In **script mode** you save lines in a file such as `hello.py` and run `python3 hello.py`; the lines run from top to bottom.

A **statement** is one complete instruction, usually one line. The simplest useful one is a call to `print`, which shows a value on the screen:

```python
print("Hello, world")
```

A **comment** starts with `#` and runs to the end of the line. Python ignores comments; they are notes for human readers. Good comments explain *why* the code does something, not what it plainly does.

Python is strict about **indentation**. Lines that belong together inside an `if`, a loop or a function must be indented by the same amount, usually four spaces. Many languages use curly braces `{ }` for this; Python uses the indentation itself, so it is part of the meaning, not just style.

## Variables and assignment

A **variable** is a name that refers to a value. You create or change one with an **assignment statement**:

```python
score = 0
score = score + 10
```

Read `=` as "becomes", not "equals". The right-hand side is worked out first using the current values, then the name on the left is made to refer to the result. So the second line takes the old score, 0, adds 10, and makes `score` refer to 10. A mathematician would say `score = score + 10` is false; a programmer reads it as an update. Python has a shorthand for this: `score += 10`.

Rules for names in Python: they may contain letters, digits and underscores, must not start with a digit, are case-sensitive (`Total` and `total` are different), and cannot be a reserved **keyword** such as `if`, `for` or `class`. By convention Python programmers write variable names in lower case with underscores, such as `total_price`. Choosing clear names is one of the cheapest ways to make a program easier to understand.

It helps to picture a variable as a label tied to a value, not as a box holding the value. Two labels can be tied to the same value, which matters later when that value can be changed (see the worked examples).

## Types

Every value has a **type**, which decides what the value can do. The core types in Python are:

| Type | Example values | Used for |
|---|---|---|
| `int` | `0`, `-7`, `2026` | whole numbers, any size |
| `float` | `3.14`, `-0.5`, `1e6` | numbers with a fractional part |
| `str` | `"cat"`, `'42'`, `""` | text (strings of characters) |
| `bool` | `True`, `False` | yes/no answers |
| `NoneType` | `None` | "no value here" |

You can ask for a value's type with `type(value)`. Note that `"42"` with quotes is a string, not a number: it is the two characters 4 and 2.

Python is **dynamically typed**: a variable has no fixed type, the value does, and a name may refer to an int now and a string later. Languages such as Java and C are **statically typed**: you declare a variable's type and the compiler checks every use before the program runs. Static typing catches some mistakes earlier; dynamic typing is quicker to write. Python is also **strongly typed** in the sense that it will not silently mix types in surprising ways: `"3" + 4` is an error, not 7 and not `"34"`. You must convert explicitly with `int("3")` or `str(4)`. JavaScript, by contrast, would turn that expression into the string `"34"`.

## Expressions and operators

An **expression** is anything that produces a value: `2 + 3`, `price * 1.17`, `name`. Python follows the usual order of operations: brackets first, then powers (`**`), then multiplication and division, then addition and subtraction. When in doubt, add brackets.

Arithmetic operators worth knowing:

- `+ - *` add, subtract and multiply.
- `/` is true division and always gives a float: `7 / 2` is `3.5`.
- `//` is floor division and rounds down: `7 // 2` is `3`.
- `%` is the remainder (modulo): `7 % 2` is `1`. It is very useful for "is this number even?" (`n % 2 == 0`) and for wrapping around, like clock hours.
- `**` is a power: `2 ** 10` is `1024`.

Some operators also work on strings: `+` joins strings and `*` repeats them.

**Comparison operators** produce booleans: `==` (equal), `!=` (not equal), `<`, `<=`, `>`, `>=`. Do not mix up `=` (assignment) with `==` (comparison). **Logical operators** combine booleans: `and` is true only if both sides are true, `or` is true if at least one side is, and `not` flips a value. Python stops working out `and`/`or` as soon as the answer is known, which is called **short-circuit evaluation**: in `x != 0 and 10 / x > 1`, the division never runs when `x` is 0.

Every value can be used as a condition. Zero, empty strings, empty collections and `None` count as false ("falsy"); almost everything else counts as true ("truthy").

## Making decisions: if, elif, else

Programs need to choose. The `if` statement runs a block only when a condition is true:

```python
if temperature > 30:
    print("Hot day: drink water")
```

You can add an `else` block for the other case, and any number of `elif` ("else if") blocks in between. Python checks the conditions from top to bottom and runs only the first block whose condition is true, then skips the rest. That order matters: put the most specific or highest test first. Blocks can be **nested** inside each other, but deep nesting is hard to read; often a combined condition with `and` or an early `return` is clearer.

## Repeating work: for and while loops

A **loop** repeats a block of statements. Python has two kinds.

A **`for` loop** goes through the items of a sequence one at a time. The sequence can be a string, a list, or a range of numbers produced by `range`:

- `range(5)` gives 0, 1, 2, 3, 4 (it stops *before* 5);
- `range(2, 11, 3)` gives 2, 5, 8 (start, stop, step);
- `range(5, 0, -1)` counts down 5, 4, 3, 2, 1.

Use `for` when you know what you are looping over.

A **`while` loop** repeats as long as a condition stays true. Use it when you do not know in advance how many repetitions you need, such as "keep asking until the answer is valid". Something inside the loop must eventually make the condition false, or you have an **infinite loop** and the program never finishes (press Ctrl+C to stop it).

Two statements change a loop's flow. `break` leaves the loop at once. `continue` skips the rest of the current pass and goes on to the next one. A common pattern is the **accumulator**: start a variable at 0 (or an empty string or list) before the loop and add to it on each pass, so that it holds the total at the end.

## When things go wrong: errors

Mistakes fall into three groups:

- **Syntax errors**: the code breaks the language's grammar, such as a missing colon after `if x > 3`. Python refuses to start the program and points at the problem.
- **Runtime errors** (exceptions): the code is valid but something impossible happens while it runs, such as dividing by zero (`ZeroDivisionError`), adding a string to a number (`TypeError`) or converting `"seven"` with `int` (`ValueError`). Python stops and prints a **traceback** showing where it happened. You can catch expected errors with `try` and `except`.
- **Logic errors**: the program runs and finishes but gives the wrong answer, for example using `>` where you meant `>=`. These are the hardest, because nothing warns you. Testing with known answers is the main defence.

Read error messages carefully, from the bottom line up: the last line names the error, the lines above show where.

## Worked examples

**Example 1: types and operators.**

```python
age = 16
height = 1.72
name = "Dana"
is_member = True
nothing = None
for value in [age, height, name, is_member, nothing]:
    print(repr(value), type(value).__name__)
print(7 / 2, 7 // 2, 7 % 2, 2 ** 10)
print("3" + "4", int("3") + int("4"), "ab" * 3)
```

Output:

```
16 int
1.72 float
'Dana' str
True bool
None NoneType
3.5 3 1 1024
34 7 ababab
```

`repr` shows a value the way you would type it in code, which is why the string appears with quotes. Joining the strings `"3"` and `"4"` gives `"34"`, while converting them to ints first gives 7.

**Example 2: a grading rule with if/elif/else.** The boundaries are checked from the highest down, so each score lands in the first band it qualifies for.

```python
def grade(score):
    if score >= 90:
        return "A"
    elif score >= 75:
        return "B"
    elif score >= 50:
        return "C"
    else:
        return "F"

for s in [95, 90, 74, 50, 12]:
    print(s, grade(s))
```

Output:

```
95 A
90 A
74 C
50 C
12 F
```

Check the edges: 90 meets `>= 90` so it is an A; 74 fails `>= 75` and meets `>= 50` so it is a C. Testing exactly at the boundaries is how you catch `>` versus `>=` mistakes. (Functions, defined with `def`, are covered fully in the next lesson.)

**Example 3: FizzBuzz.** A classic exercise: for 1 to 15, print "Fizz" for multiples of 3, "Buzz" for multiples of 5, and "FizzBuzz" for multiples of both.

```python
for n in range(1, 16):
    if n % 15 == 0:
        word = "FizzBuzz"
    elif n % 3 == 0:
        word = "Fizz"
    elif n % 5 == 0:
        word = "Buzz"
    else:
        word = str(n)
    print(word, end=" ")
print()
```

Output:

```
1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz 
```

The test for 15 must come first. If the test for 3 came first, 15 would print "Fizz" and the `elif` for 15 would never be reached. `end=" "` tells `print` to end with a space instead of a new line.

**Example 4: an accumulator.**

```python
prices = [4.50, 12.00, 3.25, 8.25]
total = 0
for p in prices:
    total += p
average = total / len(prices)
print(f"total {total:.2f}, average {average:.2f}")
print(f"most expensive {max(prices):.2f}")
```

Output:

```
total 28.00, average 7.00
most expensive 12.00
```

4.50 + 12.00 + 3.25 + 8.25 = 28.00, and 28.00 / 4 = 7.00. The `f` before the quotes makes an **f-string**, in which `{...}` is replaced by a value; `:.2f` formats it with two decimal places.

**Example 5: a while loop whose length is not known in advance.** The Collatz rule says: if n is even, halve it; if odd, replace it with 3n + 1. Starting from 6, how many steps until we reach 1?

```python
n = 6
steps = 0
while n != 1:
    if n % 2 == 0:
        n = n // 2
    else:
        n = 3 * n + 1
    steps += 1
    print(n, end=" ")
print()
print("steps:", steps)
```

Output:

```
3 10 5 16 8 4 2 1 
steps: 8
```

By hand: 6 → 3 → 10 → 5 → 16 → 8 → 4 → 2 → 1, which is 8 steps. (Whether this rule reaches 1 from every starting number is a famous unsolved problem in mathematics.)

**Example 6: break, continue and range.**

```python
for i in range(10):
    if i == 3:
        continue
    if i == 6:
        break
    print(i, end=" ")
print()
print(list(range(5)), list(range(2, 11, 3)), list(range(5, 0, -1)))
```

Output:

```
0 1 2 4 5 
[0, 1, 2, 3, 4] [2, 5, 8] [5, 4, 3, 2, 1]
```

3 is skipped by `continue`, and the loop stops at 6 because of `break`, so 6 to 9 never print.

**Example 7: catching runtime errors.**

```python
text = "42"
try:
    print(text + 1)
except TypeError as err:
    print("TypeError:", err)
print(int(text) + 1)
for word in ["7", "seven"]:
    try:
        print(int(word) * 2)
    except ValueError:
        print(f"{word!r} is not a whole number")
```

Output:

```
TypeError: can only concatenate str (not "int") to str
43
14
'seven' is not a whole number
```

**Example 8: two names, one value.** Lists can be changed in place; strings cannot.

```python
a = [1, 2, 3]
b = a
b.append(4)
print(a)
s = "cat"
t = s
t = t + "s"
print(s, t)
```

Output:

```
[1, 2, 3, 4]
cat cats
```

`b = a` does not copy the list; both names are tied to the same list, so changing it through `b` is visible through `a`. With the string, `t + "s"` builds a new string and ties `t` to it, leaving `s` alone. Values that cannot be changed in place, such as ints, floats, strings and booleans, are called **immutable**; lists are **mutable**.

## Common mistakes

- Writing `=` when you mean `==` in a condition.
- Forgetting that `input()` always returns a string, so `input("Age? ") + 1` fails until you convert with `int(...)`.
- Off-by-one errors with `range`: `range(1, 10)` stops at 9, not 10.
- Inconsistent indentation, or mixing tabs and spaces.
- A `while` loop whose condition never becomes false.
- Putting a broad `elif` test before a narrower one, so the narrow case is never reached.
- Comparing floats with `==` (see the previous lesson); compare with a tolerance instead.
- Thinking `b = a` copies a list. Use `a.copy()` or `list(a)` for a separate copy.

## Key terms

- **variable**: a name that refers to a value.
- **assignment**: a statement such as `x = 5` that makes a name refer to a value.
- **type**: the kind of a value, which decides what operations it supports.
- **dynamic typing**: types belong to values and are checked while the program runs.
- **static typing**: types belong to variables and are checked before the program runs.
- **expression**: code that produces a value.
- **boolean**: a value that is either `True` or `False`.
- **conditional**: an `if` statement that chooses which block runs.
- **loop**: a structure that repeats a block, such as `for` or `while`.
- **iteration**: one pass through a loop.
- **accumulator**: a variable that collects a running total or result inside a loop.
- **exception**: an error raised while a program runs, which can be caught with `try`/`except`.
- **mutable / immutable**: whether a value can be changed in place after it is created.

## Check yourself

1. After `x = 4` and then `x = x * 3 - 2`, what is `x`?
Answer: 10, because the right side uses the old value: 4 × 3 − 2 = 10.

2. What are `17 // 5`, `17 % 5` and `17 / 5` in Python?
Answer: 3, 2 and 3.4.

3. What does `"5" * 3` give, and what about `int("5") * 3`?
Answer: the string `"555"`, and the int 15.

4. Which numbers does `range(3, 12, 4)` produce?
Answer: 3, 7 and 11.

5. In the grading example, what grade does a score of 75 get, and why?
Answer: B. It fails `score >= 90` and then meets `score >= 75`, the first true condition.

6. When should you prefer a `while` loop to a `for` loop?
Answer: when you do not know in advance how many repetitions you need and must keep going until a condition changes.

7. Name the three kinds of error and give one example of each.
Answer: syntax error (missing colon), runtime error or exception (dividing by zero), logic error (using `>` instead of `>=` and getting a wrong answer without any message).

8. Why is `x != 0 and 10 / x > 1` safe when `x` is 0?
Answer: short-circuit evaluation: `x != 0` is false, so Python never evaluates the division.

## Sources and further reading
- [Python documentation](https://docs.python.org/3/): the official tutorial, sections 3 ("An Informal Introduction to Python") and 4 ("More Control Flow Tools"), and the built-in types reference.
- [Allen Downey, Think Python 2e](https://greenteapress.com/wp/think-python-2e/): chapters 2, 5 and 7 on variables, conditionals and iteration.
- [MIT OpenCourseWare](https://ocw.mit.edu): the introductory computer science and programming in Python course.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Type system", "Control flow" and "Collatz conjecture".
