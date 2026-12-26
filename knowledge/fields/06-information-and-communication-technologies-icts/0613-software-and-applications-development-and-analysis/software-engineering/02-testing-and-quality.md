---
title: Testing and software quality
subject: 0613/software-engineering
order: 2
levels: [6]
sources: [python-docs, wikipedia-en, wikibooks]
further_reading: [mit-ocw, pro-git]
---
# Testing and software quality

Every non-trivial program has bugs. The question is whether they are found by the developers, quickly and cheaply, or by users, slowly and expensively. This lesson is about the practices that move bug-finding earlier and keep code healthy as it grows: the different levels of automated tests, test-driven development, systematic debugging, continuous integration, linting and static analysis, refactoring, and ways of measuring quality. It builds on the short introduction in the programming lesson "Building real software" and goes deeper, with working Python examples.

## Why test, and what tests can and cannot do

A **test** runs some code with chosen inputs and checks the result against an expectation. Automated tests can be re-run in seconds after every change, which gives developers the confidence to change code at all: without tests, every edit risks silently breaking something that used to work (a **regression**).

Testing has a hard limit. Edsger Dijkstra pointed out around 1970 that testing can show that bugs are present, but never that they are absent. A function that adds two 64-bit integers has about 3.4 × 10^38 possible inputs; nobody can try them all. So testers choose inputs cleverly:

- **Equivalence partitioning**: divide the inputs into groups that should behave alike (negative, zero, positive) and test one from each.
- **Boundary value analysis**: test at and next to each boundary, where off-by-one mistakes live: for "ages 18 to 65", try 17, 18, 65 and 66.
- **Error cases**: empty input, missing files, a network that does not answer.

Well-named tests also document the rules they check.

## Levels of testing

Tests are usually described by how much of the system they exercise.

| Level | What it tests | Speed | Example |
|---|---|---|---|
| unit | one function or class, alone | milliseconds | the leap-year function |
| integration | several parts working together | seconds | the service plus a real database |
| end-to-end (system) | the whole application, as a user would | seconds to minutes | a browser robot logs in and places an order |
| acceptance | whether the system meets the requirements | varies | the customer's agreed scenarios |

To test a unit alone, its collaborators (a database, a payment service, the clock) are often replaced by **test doubles**. A **stub** returns fixed answers; a **fake** is a working but simplified version, such as an in-memory database; a **mock** also records how it was called so the test can check the interaction. Python provides `unittest.mock` for this. Worked example 2 uses it. Doubles make tests fast and reliable, but a test that only talks to mocks can pass while the real parts do not fit together, which is why integration tests are still needed.

A widely used guideline, popularised by Mike Cohn, is the **test pyramid**: many fast unit tests at the bottom, fewer integration tests in the middle, and a small number of slow end-to-end tests at the top. End-to-end tests are the most realistic but also the slowest and the most likely to be **flaky**, meaning they sometimes fail for reasons unrelated to the code, such as timing or network delays. Flaky tests are dangerous because people learn to ignore failures.

A good unit test follows the **Arrange–Act–Assert** shape: set up the inputs, call the code, check the result. It tests one behaviour, does not depend on other tests or on the order they run in, and gives the same result every time.

## Test-driven development

In **test-driven development (TDD)**, a practice associated with Kent Beck and the Extreme Programming movement of the late 1990s and early 2000s, tests are written *before* the code. The cycle is short and repeated many times an hour:

1. **Red**: write a small test for the next bit of behaviour, and watch it fail. (A test you have never seen fail might not be testing anything.)
2. **Green**: write the simplest code that makes it pass.
3. **Refactor**: tidy the code and tests while all tests stay green.

Supporters say TDD keeps designs simple and testable, since code written to be tested first ends up loosely coupled, and that the growing test suite makes later changes safe. Critics say it can slow early exploration and push developers towards many small tests of implementation details. Research results on its effect on quality and productivity are mixed. Many teams use it for logic with clear rules, such as calculations and parsers, and write tests after the code elsewhere. Worked example 1 shows one red–green cycle.

## Debugging methods

When a test fails or a user reports a problem, **debugging** begins. The most reliable approach is the scientific method:

1. **Reproduce** the failure, ideally as an automated test.
2. **Minimise** it: shrink the input and the steps until only what matters remains.
3. **Hypothesise** a cause from the evidence: the error message, the stack trace, logs.
4. **Experiment** to confirm or reject the hypothesis: add logging, use assertions, or step through the code with a **debugger** (Python's `pdb`, started by calling `breakpoint()`), which lets you pause, inspect variables and run line by line.
5. **Fix the cause**, not the symptom, and keep the test so the bug cannot return.

Several techniques narrow the search quickly. **Bisection** halves the search space each step: if version 0 worked and version 63 fails, test version 31, then whichever half contains the change, and so on. Git automates this over commits with `git bisect`, and worked example 3 shows why it needs only about six tests for 64 versions. **Delta debugging** applies the same halving idea to a failing input, removing parts while the failure remains. **Logging** with levels (debug, info, warning, error) records what a program did, which is often the only evidence for problems in production. And explaining the code aloud, line by line, to a colleague or a rubber duck often reveals the faulty assumption.

## Continuous integration

**Continuous integration (CI)** means that every developer merges their work into the shared main branch frequently, at least daily, and that every change is automatically built and tested. The practice was popularised by Extreme Programming in the late 1990s. Today a CI service (such as GitHub Actions, GitLab CI or Jenkins) runs a **pipeline** on every push or pull request, typically:

1. check out the code and install dependencies;
2. run linters and formatters in check mode;
3. run the unit tests, then the integration tests;
4. measure coverage and build the deliverable (a package, a container image, an app).

If any step fails, the change is not merged until it is fixed. Because the pipeline runs in a clean environment, CI catches "works on my machine" problems, and because changes are small, integration problems stay small. **Continuous delivery** goes further: every change that passes the pipeline is ready to release, and **continuous deployment** releases it automatically. These depend on a fast, trustworthy test suite; a pipeline that takes an hour or fails at random is soon worked around.

## Linting and static analysis

**Static analysis** examines source code without running it. The original **lint** was written by Stephen C. Johnson at Bell Labs in 1978 to flag suspicious constructs in C programs, and the name stuck for the whole family of tools. A modern linter finds unused variables and imports, unreachable code, names used before being defined, and style problems. Related tools include:

- **formatters**, which rewrite code into one consistent layout (Black and Ruff for Python, Prettier for JavaScript), ending arguments about style in reviews;
- **type checkers**, which use type annotations to find mistakes such as passing a string where a number is expected (mypy for Python, the TypeScript compiler for JavaScript);
- **security scanners**, which look for known risky patterns and for dependencies with published vulnerabilities.

These tools run in seconds, in the editor and in CI. Their limit is **false positives**, warnings about code that is actually fine, so teams tune the rules.

## Refactoring

**Refactoring** means changing the internal structure of code without changing its external behaviour, to make it easier to understand and change. The term was made widely known by Martin Fowler's 1999 book *Refactoring*, which catalogued small, safe transformations, each with a name: Extract Function, Rename Variable, Inline Variable, Replace Conditional with Polymorphism, Introduce Parameter Object, and many more.

Refactoring is prompted by **code smells**, signs that the design could be better: duplicated code, very long functions, long parameter lists, a class that changes for many unrelated reasons, or comments that apologise for confusing code. The discipline is to take small steps and run the tests after each one; tests are what make refactoring safe. A useful habit is to separate refactoring from behaviour changes: first a commit that only restructures, with all tests still passing, then a commit that adds the new feature. This makes both easier to review and, if something breaks, easier to bisect.

Without regular refactoring, code accumulates **technical debt**: shortcuts that save time now but make every later change slower, like interest on a loan. Some debt is a reasonable trade-off; unmanaged debt eventually makes a system too risky to change.

## Measuring quality

Quality has many dimensions (correctness, reliability, performance, security, usability, maintainability), and no single number captures it. Useful measurements include:

- **Code coverage**: the percentage of lines (or branches) run by the tests. Low coverage reveals untested code; high coverage does not prove good tests, because a test can run a line without checking its result. Worked example 4 measures line coverage by hand.
- **Cyclomatic complexity**, defined by Thomas McCabe in 1976: the number of independent paths through a function, roughly one plus the number of decision points. Functions with high complexity are harder to understand and need more tests to cover; many teams flag functions above a threshold, often around 10, for splitting.
- **Mutation testing**: a tool makes small deliberate bugs ("mutants"), such as changing `<` to `<=`, and checks whether the tests fail. Surviving mutants show where tests are weak.
- **Defect data**: how many bugs are found after release, how long they take to fix, and which modules produce the most.
- **Delivery measures**, such as how often a team releases, how long a change takes to reach users, and how often releases cause failures.

Any measure that becomes a target can be gamed (Goodhart's law): demand 100% coverage and you get tests that run code without checking anything. Use metrics as questions ("why is this module's complexity so high?"), not as verdicts.

## Worked examples

**Example 1: one TDD cycle.** The tests are written first from the leap-year rule. The first attempt is the simplest code that could work; one test fails, which tells us exactly what is missing. The second attempt passes everything.

```python
import unittest

# Step 1 (red): write the tests first, from the rules.
# A year is a leap year if divisible by 4, except century years,
# which must also be divisible by 400.
class LeapYearTests(unittest.TestCase):
    def test_ordinary_year(self):
        self.assertFalse(is_leap(2023))
    def test_divisible_by_4(self):
        self.assertTrue(is_leap(2024))
    def test_century(self):
        self.assertFalse(is_leap(1900))
    def test_divisible_by_400(self):
        self.assertTrue(is_leap(2000))

def run_tests():
    names = unittest.defaultTestLoader.getTestCaseNames(LeapYearTests)
    for name in names:                      # sorted alphabetically
        result = unittest.TestResult()
        LeapYearTests(name).run(result)
        print("  pass" if result.wasSuccessful() else "  FAIL", name)

# Step 2: the simplest code that might work.
def is_leap(year):
    return year % 4 == 0
print("first attempt:")
run_tests()

# Step 3 (green): handle the century rule, then run every test again.
def is_leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
print("second attempt:")
run_tests()
```

Output:

```
first attempt:
  FAIL test_century
  pass test_divisible_by_4
  pass test_divisible_by_400
  pass test_ordinary_year
second attempt:
  pass test_century
  pass test_divisible_by_4
  pass test_divisible_by_400
  pass test_ordinary_year
```

The small runner loads the test names (in alphabetical order), runs each test separately and prints pass or FAIL. With `year % 4 == 0`, 1900 counts as a leap year, so `test_century` fails: that is the "red" step. The rule says century years are leap years only if divisible by 400: 1900 ÷ 400 = 4.75, so 1900 is not, while 2000 ÷ 400 = 5, so 2000 is. The second version encodes that, and all four tests go green. (In a normal project you would just run `python -m unittest` or `pytest`, which print a similar report with timings.)

**Example 2: a unit test with a mock.** The function converts prices using an exchange-rate service. In production that service makes network calls; in the unit test, a `Mock` stands in for it.

```python
from unittest.mock import Mock

# Code under test: converts a price using a rate service.
def price_in(currency, amount_gbp, rates):
    if amount_gbp < 0:
        raise ValueError("amount must not be negative")
    rate = rates.get_rate("GBP", currency)   # in production: a network call
    return round(amount_gbp * rate, 2)

# Unit test: replace the real service with a mock that returns a fixed rate.
rates = Mock()
rates.get_rate.return_value = 1.17
print(price_in("EUR", 20.00, rates))
rates.get_rate.assert_called_once_with("GBP", "EUR")    # was it used correctly?
print("calls:", rates.get_rate.call_args_list)

# The mock can also simulate failures that are hard to cause for real.
rates.get_rate.side_effect = TimeoutError("rate service did not answer")
try:
    price_in("USD", 10.00, rates)
except TimeoutError as err:
    print("error passed on:", err)
```

Output:

```
23.4
calls: [call('GBP', 'EUR')]
error passed on: rate service did not answer
```

The mock is told to return 1.17, so 20.00 × 1.17 = 23.40, printed by Python as `23.4`. `assert_called_once_with` checks the interaction: the code asked for the GBP to EUR rate exactly once. Setting `side_effect` makes the mock raise a timeout, a failure that would be hard to produce reliably with a real service, and shows that `price_in` passes it on to its caller. A real project would also have an integration test against the actual service.

**Example 3: bisection.** Sixty-four versions are numbered 0 to 63; version 0 is known to work and version 63 is known to fail. The search does not know that the bug arrived in version 37.

```python
# 64 versions of a program; somewhere a change broke it.
# In real life each check means building that version and running a test,
# which is what `git bisect` automates.
FIRST_BAD = 37                      # unknown to the search

def test_passes(version):
    return version < FIRST_BAD

def first_bad_version(good, bad):
    """good passes, bad fails; return the first failing version."""
    steps = 0
    while bad - good > 1:
        middle = (good + bad) // 2
        steps += 1
        ok = test_passes(middle)
        print(f"step {steps}: test version {middle:2d} -> {'good' if ok else 'bad'}")
        if ok:
            good = middle
        else:
            bad = middle
    return bad, steps

version, steps = first_bad_version(good=0, bad=63)
print(f"first bad version: {version} (found in {steps} tests)")
```

Output:

```
step 1: test version 31 -> good
step 2: test version 47 -> bad
step 3: test version 39 -> bad
step 4: test version 35 -> good
step 5: test version 37 -> bad
step 6: test version 36 -> good
first bad version: 37 (found in 6 tests)
```

Each test halves the range of suspects: 63 → 32 → 16 → 8 → 4 → 2 → 1 version. Starting with 62 suspects between the known good and bad versions, about log2(62) ≈ 6 tests are enough, where checking one version at a time could take up to 62. With a thousand commits, bisection needs only about ten tests. The same halving is what `git bisect` does when you mark commits as good or bad.

**Example 4: measuring complexity and coverage.** The program computes the cyclomatic complexity of a shipping-cost function from its syntax tree, then traces which of its lines two tests actually run.

```python
import ast
import inspect
import sys

def shipping(weight, express, country):
    if weight <= 0:
        raise ValueError("weight must be positive")
    cost = 3.0 if weight < 1 else 3.0 + 1.2 * (weight - 1)
    if express:
        cost *= 2
    if country != "UK":
        cost += 5.0
    return round(cost, 2)

# 1. Cyclomatic complexity: 1 + the number of decision points.
def complexity(func):
    tree = ast.parse(inspect.getsource(func))
    decisions = (ast.If, ast.IfExp, ast.For, ast.While, ast.BoolOp, ast.ExceptHandler)
    return 1 + sum(isinstance(node, decisions) for node in ast.walk(tree))

print("cyclomatic complexity:", complexity(shipping))

# 2. Line coverage: record which lines of the function the tests run.
executed = set()
def tracer(frame, event, arg):
    if frame.f_code is shipping.__code__ and event == "line":
        executed.add(frame.f_lineno)
    return tracer

sys.settrace(tracer)
assert shipping(0.5, False, "UK") == 3.0      # the only two tests so far
assert shipping(3, True, "UK") == 10.8
sys.settrace(None)

lines, start = inspect.getsourcelines(shipping)
body = range(start + 1, start + len(lines))   # skip the def line
missed = [n for n in body if n not in executed]
print(f"line coverage: {len(body) - len(missed)}/{len(body)} lines")
for n in missed:
    print("  never run:", lines[n - start].strip())
```

Output:

```
cyclomatic complexity: 5
line coverage: 6/8 lines
  never run: raise ValueError("weight must be positive")
  never run: cost += 5.0
```

The function has four decision points (three `if` statements and one conditional expression), so its complexity is 1 + 4 = 5, meaning at least five tests are needed to follow every independent path. Checking the second test by hand: 3 kg costs 3.0 + 1.2 × 2 = 5.4, doubled for express to 10.8. The trace shows that the tests never try a non-positive weight or a country other than the UK, so two of the eight body lines never run. Coverage cannot say whether those lines are right; it only shows where to write the next tests. Real projects use the `coverage.py` tool, which works on the same tracing principle and also measures branches.

## Common mistakes

- Testing only typical inputs and never the boundaries, empty inputs or error paths.
- Writing tests that depend on each other, on the current date or on the network, so they fail at random.
- Mocking so much that the tests pass while the real components do not work together.
- Never seeing a new test fail, so not noticing that it checks nothing.
- Debugging by changing things at random instead of forming and testing hypotheses.
- Letting the CI pipeline stay red, or retrying flaky tests until they pass instead of fixing them.
- Mixing refactoring and new features in one large change.
- Treating 100% coverage as proof of quality.

## Key terms

- **regression**: a bug in something that used to work, introduced by a later change.
- **boundary value analysis**: choosing test inputs at and next to the edges of valid ranges.
- **unit test**: a test of one small part of a program, isolated from the rest.
- **integration test**: a test of several parts working together.
- **end-to-end test**: a test of the whole system through its user interface or public API.
- **test double**: a stand-in for a real component in a test (stub, fake or mock).
- **mock**: a test double that also records how it was called.
- **flaky test**: a test that sometimes passes and sometimes fails without any code change.
- **test-driven development**: writing a failing test before writing the code that makes it pass.
- **bisection**: finding a fault by repeatedly halving the set of suspects.
- **continuous integration**: merging often, with every change automatically built and tested.
- **static analysis**: checking code for problems without running it.
- **refactoring**: improving code's structure without changing its behaviour.
- **technical debt**: the future cost of shortcuts taken in design or code.
- **code coverage**: the proportion of code that the tests execute.
- **cyclomatic complexity**: the number of independent paths through a piece of code.

## Check yourself

1. A function accepts exam marks from 0 to 100. Which inputs would boundary value analysis suggest?
Answer: -1, 0, 1, 99, 100 and 101 (just outside, on, and just inside each boundary).

2. Why should a team have many more unit tests than end-to-end tests?
Answer: unit tests are fast, precise about where a fault is and rarely flaky; end-to-end tests are slow and fragile, so a few of them check the main journeys.

3. In TDD, why must you watch a new test fail before writing the code?
Answer: a test that has never failed might not be testing anything, for example because it checks the wrong thing or is never run.

4. Version 1 of a program worked and version 1024 fails. About how many tests does bisection need to find the first bad version?
Answer: about 10, since 2^10 = 1024.

5. What is the difference between refactoring and fixing a bug?
Answer: refactoring changes structure but keeps behaviour exactly the same; a bug fix deliberately changes behaviour.

6. A function has two `if` statements and one `while` loop. What is its cyclomatic complexity?
Answer: 1 + 3 = 4.

7. Your tests reach 100% line coverage. Name one kind of bug they can still miss.
Answer: for example, a wrong result in a line that runs but whose output no test checks, a missing case the code does not handle at all, or a wrong boundary (`<` instead of `<=`).

8. What does a CI pipeline do when a developer opens a pull request?
Answer: it builds the code in a clean environment and runs the automatic checks, such as linters and tests, and reports whether the change passes before it is merged.

## Sources and further reading
- [Python documentation](https://docs.python.org/3/): the `unittest`, `unittest.mock`, `pdb`, `logging`, `ast` and `sys.settrace` pages.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Software testing", "Test-driven development", "Continuous integration", "Lint (software)", "Code refactoring", "Cyclomatic complexity", "Code coverage" and "Mutation testing".
- [MIT OpenCourseWare](https://ocw.mit.edu): the software construction course readings on testing, debugging and code review.
- [Scott Chacon and Ben Straub, Pro Git](https://git-scm.com/book/en/v2): the section on debugging with git, including `git bisect`.
- [Wikibooks](https://en.wikibooks.org): books on software engineering and Python programming.
