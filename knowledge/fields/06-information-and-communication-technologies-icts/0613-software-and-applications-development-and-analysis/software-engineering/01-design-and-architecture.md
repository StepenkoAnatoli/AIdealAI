---
title: Software design and architecture
subject: 0613/software-engineering
order: 1
levels: [6, 7]
sources: [wikipedia-en, python-docs, wikibooks]
further_reading: [mit-ocw]
---
# Software design and architecture

A program of a hundred lines can be held in one person's head. A system of a million lines, worked on by dozens of people for ten years, cannot. Software engineering is the discipline of building such systems so that they do what people need and can still be understood, tested and changed long after they were first written. This lesson covers the early and structural parts of that work: finding out what to build (requirements), dividing a system into modules, judging a design by its coupling and cohesion, the common design patterns, the large-scale shapes of systems (layered and client-server architectures), and the human practices of code review and documentation that keep a codebase healthy. The examples are in Python, but the ideas apply in any language.

## Requirements: deciding what to build

Many projects fail not because the code is bad but because the wrong thing was built. **Requirements engineering** is the work of discovering, writing down and agreeing what a system must do.

Requirements come in two broad kinds:

- **Functional requirements** say what the system does: "a borrower can renew a loan up to twice", "the system emails a reminder when a book is overdue".
- **Non-functional requirements** (quality attributes) say how well it does it: performance ("search results in under one second for 95% of queries"), security, availability, accessibility, maintainability, cost.

Non-functional requirements often shape the architecture more than functional ones. Good requirements are specific and testable: "the site should be fast" cannot be checked; "the home page loads within two seconds on a typical mobile connection" can. They are gathered by interviewing and watching users and by building quick prototypes, because people often cannot say what they need until they see something.

Traditional projects write a specification document; agile teams more often write **user stories** in the form "As a *borrower*, I want *to renew a book online* so that *I do not have to visit the library*", each with **acceptance criteria** that say when it is done. Teams **prioritise**, for example sorting items into Must, Should, Could and Won't have this time (MoSCoW), and revisit requirements in short iterations as everyone learns.

## Modularity and information hiding

The central technique for managing complexity is to divide a system into **modules**: parts with a clear purpose that can be understood, built and tested separately. A module might be a function, a class, a file, a package or a whole service.

The most influential answer to "how should we split a system?" came from David Parnas in 1972. He argued that each module should **hide a design decision** that is likely to change, such as a data format, an algorithm or which database is used, behind a stable **interface**. Other modules use only the interface, so when the hidden decision changes, only one module needs editing. This principle is called **information hiding**, and it is the idea behind encapsulation in object-oriented programming, behind public and private parts of a class, and behind APIs.

A useful test of a design: list the decisions most likely to change and check that each is hidden inside a single module.

## Coupling and cohesion

Two measures, introduced in the 1970s by Wayne Stevens, Glenford Myers and Larry Constantine as part of "structured design", are still the best quick way to judge a modular design.

**Coupling** is how much modules depend on each other. Tight coupling means one module knows a lot about another's internals: it reaches into its data, relies on the order in which it does things, or creates its specific helper objects itself. Then a change in one forces changes in the other. **Loose coupling** means modules interact only through small, stable interfaces.

**Cohesion** is how closely the contents of one module belong together. A cohesive module does one job, such as "calculate tax" or "talk to the payment provider". A module called `utils` containing date formatting, password hashing and PDF generation has low cohesion: unrelated reasons to change all land in the same file.

The goal is **high cohesion and low coupling**. Some practical signs of trouble:

| Smell | What it suggests |
|---|---|
| changing one feature means editing many files | the feature is spread out (low cohesion) |
| you cannot test a class without a database or network | it is tightly coupled to its collaborators |
| two modules import each other | a dependency cycle; they cannot be understood apart |
| a class with dozens of methods on unrelated topics | low cohesion; it should be split |
| code that reaches through objects, like `order.customer.address.city.name` | it depends on others' internal structure |

A widely used technique for loosening coupling is **dependency injection**: instead of a module creating the objects it depends on, they are passed in from outside. The module then depends only on what its collaborators can do (an interface), not on which concrete class they are. Worked example 1 shows the difference this makes for testing. A related guideline is to make high-level policy code depend on abstractions, with low-level details such as databases plugged in at the edges; Robert C. Martin popularised this as the dependency inversion principle, one of the five "SOLID" principles of object-oriented design.

## Design patterns

As programmers solved similar problems again and again, they noticed recurring good solutions. A **design pattern** is a named, reusable solution to a common design problem in a given context. The idea was popularised by the 1994 book *Design Patterns: Elements of Reusable Object-Oriented Software* by Erich Gamma, Richard Helm, Ralph Johnson and John Vlissides (the "Gang of Four"), which described 23 patterns in three groups. A few that every developer meets:

| Group | Pattern | Problem it solves |
|---|---|---|
| creational | Factory | create objects without the caller naming the concrete class |
| creational | Singleton | exactly one shared instance (often overused; makes testing harder) |
| structural | Adapter | make a class with the wrong interface fit the one you need |
| structural | Decorator | add behaviour to an object by wrapping it |
| structural | Facade | give a simple front to a complicated subsystem |
| behavioural | Strategy | swap one algorithm for another at run time |
| behavioural | Observer | let many objects react when one object changes |
| behavioural | Command | turn a request into an object, so it can be queued or undone |

Patterns give teams a shared vocabulary ("make pricing a strategy"), but they are tools, not goals; used where the problem does not exist, they only add layers. In languages with first-class functions, a strategy can simply be a function passed as an argument. Worked example 2 shows Strategy and Observer.

## Architecture: the large-scale shape

**Software architecture** is the set of high-level decisions about a system's structure: its main parts, how they communicate and which technologies they use. These decisions are expensive to change later, so they deserve the most thought.

**Layered architecture** stacks the system in layers, each using only the one below it. A typical business application has:

1. **Presentation layer**: the user interface or API that people and other programs talk to.
2. **Service (business logic) layer**: the rules of the domain, such as how grades are calculated or when a loan is overdue.
3. **Data access layer**: reading and writing storage, often through **repository** objects.
4. The **database** itself.

Layers separate concerns: designers can change the screens without touching the rules, and the team can switch databases by rewriting only the data layer. The cost is some extra code passing data between layers. Worked example 3 swaps one storage technology for another without changing the rules or the display.

**Client-server architecture** divides work between **clients**, which request services (browsers, phone apps), and **servers**, which provide them and usually hold the shared data. The web is the largest example. It centralises data and security on the server, which is easier to protect and update, at the cost of depending on the network and on the server staying up. Variations include the **three-tier** design (client, application server, database server) and **peer-to-peer** systems, where every node is both client and server.

Other common styles include **model-view-controller (MVC)**, which separates data, display and input handling and was developed by Trygve Reenskaug at Xerox PARC in the late 1970s; **event-driven** systems; and **microservices**, many small services deployed independently. Microservices let large organisations work in parallel but add network failures and operational work, so many teams are better served by a well-structured single application (a "modular monolith").

Architecture is shaped by people too. **Conway's law**, from Melvin Conway's 1968 article, observes that systems tend to mirror the communication structure of the organisations that build them: three teams will tend to produce a three-part system. Important architectural decisions should be written down with their reasons, for example as short **architecture decision records**, so that later developers know why things are as they are.

## Code review

**Code review** means having other developers read a change before it becomes part of the main codebase. Formal reviews date back at least to Michael Fagan's inspection process at IBM in the 1970s; today most teams review every change through a pull request (or merge request) on a platform that shows the difference ("diff") and lets reviewers comment line by line.

Review finds defects that tests miss, and also spreads knowledge, keeps style consistent and mentors newer developers. Authors should keep changes small (a few hundred lines can be reviewed carefully, thousands cannot), explain *why* and how the change was tested, and run the automatic checks first. Reviewers should look first at design and correctness, then readability, leaving formatting to tools; comment on the code, not the person; and review promptly.

## Documentation

Code says *what* a program does; documentation explains *why*, *how to use it* and *how it fits together*. **Comments** explain non-obvious reasons, not what each line obviously does. **Docstrings and API references** describe each public function's parameters, results and errors (in Python, `help()` shows them). A **README** tells a newcomer how to install, run and test the project, and **design documents** explain the structure and its reasoning. Wrong documentation is worse than none, so keep it in the same repository and update it in the same change as the code.

## Worked examples

**Example 1: loosening coupling with dependency injection.** A library service sends reminders for overdue books. In the commented "before" version, the class gets today's date and creates a real email sender itself, so a test would send real mail and give different results every day. In the "after" version, the clock and the sender are passed in, so a test can supply fakes.

```python
from datetime import date

# Before: the class builds its own helpers, so it is tightly coupled.
# Testing it would send real emails and depend on today's date.
#
# class LibraryReminders:
#     def run(self, loans):
#         today = date.today()
#         sender = SmtpEmailSender("mail.example.org")
#         ...

# After: the collaborators are passed in (dependency injection).
class LibraryReminders:
    def __init__(self, clock, sender):
        self.clock = clock          # anything with a today() method
        self.sender = sender        # anything with a send(to, text) method

    def run(self, loans):
        today = self.clock.today()
        count = 0
        for loan in loans:
            days_late = (today - loan["due"]).days
            if days_late > 0:
                self.sender.send(loan["email"],
                                 f"'{loan['title']}' is {days_late} days late")
                count += 1
        return count

# Fakes for testing: no network, and a date we choose.
class FixedClock:
    def __init__(self, day):
        self.day = day
    def today(self):
        return self.day

class RecordingSender:
    def __init__(self):
        self.sent = []
    def send(self, to, text):
        self.sent.append((to, text))

loans = [
    {"title": "Dune", "email": "kim@example.org", "due": date(2026, 3, 1)},
    {"title": "Emma", "email": "raj@example.org", "due": date(2026, 3, 20)},
    {"title": "Ulysses", "email": "kim@example.org", "due": date(2026, 2, 10)},
]
sender = RecordingSender()
service = LibraryReminders(FixedClock(date(2026, 3, 15)), sender)
print("reminders sent:", service.run(loans))
for message in sender.sent:
    print(message)
```

Output:

```
reminders sent: 2
('kim@example.org', "'Dune' is 14 days late")
('kim@example.org', "'Ulysses' is 33 days late")
```

With the date fixed at 15 March 2026, "Dune" (due 1 March) is 14 days late and "Ulysses" (due 10 February) is 33 days late: 18 days to the end of February 2026, which has 28 days, plus 15 in March. "Emma" is not yet due, so its `days_late` is negative and no message is sent. The `RecordingSender` keeps the messages instead of sending them, so the test can check exactly what would have gone out. `LibraryReminders` now depends only on two tiny interfaces, `today()` and `send(to, text)`, so the real email system can change without touching it.

**Example 2: the Strategy and Observer patterns.** An online shop prices delivery in several ways, and several departments want to know when an order is placed.

```python
from typing import Protocol

# Strategy: interchangeable ways of pricing delivery.
class Shipping(Protocol):
    def cost(self, weight_kg: float) -> float: ...

class Standard:
    def cost(self, weight_kg):
        return 4.00 + 1.50 * weight_kg

class Express:
    def cost(self, weight_kg):
        return 9.00 + 2.00 * weight_kg

class FreeOver:
    """Free delivery above a basket value, otherwise another strategy."""
    def __init__(self, threshold, basket_value, fallback):
        self.threshold = threshold
        self.basket_value = basket_value
        self.fallback = fallback
    def cost(self, weight_kg):
        if self.basket_value >= self.threshold:
            return 0.0
        return self.fallback.cost(weight_kg)

# Observer: other parts of the program subscribe to order events.
class EventBus:
    def __init__(self):
        self.handlers = []
    def subscribe(self, handler):
        self.handlers.append(handler)
    def publish(self, event):
        for handler in self.handlers:
            handler(event)

def checkout(order_id, weight_kg, shipping: Shipping, bus):
    price = round(shipping.cost(weight_kg), 2)
    bus.publish({"order": order_id, "shipping": price})
    return price

bus = EventBus()
bus.subscribe(lambda e: print("email:    order", e["order"], "confirmed"))
bus.subscribe(lambda e: print("accounts: record shipping", f"{e['shipping']:.2f}"))

checkout(101, 2.0, Standard(), bus)
checkout(102, 2.0, Express(), bus)
checkout(103, 2.0, FreeOver(50, 62.00, Standard()), bus)
checkout(104, 2.0, FreeOver(50, 30.00, Express()), bus)
```

Output:

```
email:    order 101 confirmed
accounts: record shipping 7.00
email:    order 102 confirmed
accounts: record shipping 13.00
email:    order 103 confirmed
accounts: record shipping 0.00
email:    order 104 confirmed
accounts: record shipping 13.00
```

Each strategy has the same `cost` method, so `checkout` does not care which one it gets. For 2 kg: Standard costs 4.00 + 1.50 × 2 = 7.00; Express costs 9.00 + 2.00 × 2 = 13.00. `FreeOver` is a strategy that wraps another one: order 103's basket of 62.00 passes the 50.00 threshold, so delivery is free, while order 104's 30.00 basket falls back to Express. Adding a new pricing rule means adding a class, not editing `checkout` (the open–closed principle). The event bus is the Observer pattern: `checkout` publishes one event and knows nothing about who listens, so new departments can subscribe without any change to the checkout code.

**Example 3: a layered design with swappable storage.** The same service and presentation code runs on top of two different data layers, one storing marks in a Python dictionary and one in an SQLite database.

```python
import sqlite3

# ---- Data layer: two interchangeable repositories --------------------
class MemoryStudentRepo:
    def __init__(self):
        self.rows = {}
    def add(self, name, marks):
        self.rows[name] = list(marks)
    def marks_for(self, name):
        return self.rows.get(name)

class SqliteStudentRepo:
    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE marks (name TEXT, mark INTEGER)")
    def add(self, name, marks):
        self.db.executemany("INSERT INTO marks VALUES (?, ?)",
                            [(name, m) for m in marks])
    def marks_for(self, name):
        rows = self.db.execute(
            "SELECT mark FROM marks WHERE name = ?", (name,)).fetchall()
        return [r[0] for r in rows] or None

# ---- Service (business) layer: the rules, no storage or display ------
class GradeService:
    def __init__(self, repo):
        self.repo = repo
    def grade(self, name):
        marks = self.repo.marks_for(name)
        if marks is None:
            raise KeyError(name)
        avg = sum(marks) / len(marks)
        letter = "A" if avg >= 70 else "B" if avg >= 60 else "C" if avg >= 50 else "F"
        return avg, letter

# ---- Presentation layer: turns results into text for people ----------
def show(service, name):
    try:
        avg, letter = service.grade(name)
        return f"{name:<6} average {avg:5.1f}  grade {letter}"
    except KeyError:
        return f"{name:<6} no such student"

for repo in (MemoryStudentRepo(), SqliteStudentRepo()):
    repo.add("Ana", [72, 81, 64])
    repo.add("Ben", [55, 48, 60])
    service = GradeService(repo)
    print(type(repo).__name__)
    for name in ("Ana", "Ben", "Cy"):
        print("  " + show(service, name))
```

Output:

```
MemoryStudentRepo
  Ana    average  72.3  grade A
  Ben    average  54.3  grade C
  Cy     no such student
SqliteStudentRepo
  Ana    average  72.3  grade A
  Ben    average  54.3  grade C
  Cy     no such student
```

Ana's average is (72 + 81 + 64) / 3 = 217 / 3 ≈ 72.3, grade A; Ben's is (55 + 48 + 60) / 3 = 163 / 3 ≈ 54.3, grade C. Both repositories give identical results because `GradeService` uses only `marks_for`, and the presentation function uses only `grade`. Each layer could be tested on its own: the grading rules with the in-memory repository, the SQL with a real database. Note that the SQLite repository uses a parameterised query.

**Example 4: measuring coupling and finding a cycle.** Tools can analyse a codebase's import graph. This program does a small version: it counts each module's **fan-out** (how many modules it depends on) and **fan-in** (how many depend on it), then uses depth-first search to find a dependency cycle.

```python
# Which module imports which? (A made-up shop application.)
imports = {
    "ui":        ["orders", "catalog"],
    "orders":    ["payments", "catalog", "db"],
    "payments":  ["db", "orders"],        # payments also imports orders!
    "catalog":   ["db"],
    "db":        [],
}

# Fan-out: how many modules each one depends on.
# Fan-in: how many modules depend on it.
fan_in = {m: 0 for m in imports}
for deps in imports.values():
    for d in deps:
        fan_in[d] += 1
for m, deps in imports.items():
    print(f"{m:<9} fan-out {len(deps)}  fan-in {fan_in[m]}")

# Find a dependency cycle with depth-first search.
def find_cycle(graph):
    state = {}                      # missing: unvisited, 1: in progress, 2: done
    path = []
    def visit(node):
        state[node] = 1
        path.append(node)
        for nxt in graph[node]:
            if state.get(nxt) == 1:                 # back to an open node
                return path[path.index(nxt):] + [nxt]
            if nxt not in state:
                found = visit(nxt)
                if found:
                    return found
        state[node] = 2
        path.pop()
        return None
    for node in graph:
        if node not in state:
            found = visit(node)
            if found:
                return found
    return None

print("cycle:", " -> ".join(find_cycle(imports)))
```

Output:

```
ui        fan-out 2  fan-in 0
orders    fan-out 3  fan-in 2
payments  fan-out 2  fan-in 1
catalog   fan-out 1  fan-in 2
db        fan-out 0  fan-in 3
cycle: orders -> payments -> orders
```

`db` has the highest fan-in, so changes to its interface are the riskiest; `ui` has fan-in 0, so it can change freely. The search starts at `ui`, goes to `orders`, then to `payments`, whose dependency `orders` is still "in progress" on the current path: a cycle. Because `orders` and `payments` import each other, neither can be understood, tested or reused without the other. A common fix is to move the shared piece into a new module that both depend on, or to have `payments` publish an event that `orders` listens for, so the dependency runs one way only.

## Common mistakes

- Starting to code before agreeing what "done" means, then building the wrong thing.
- Writing vague requirements such as "fast" or "user-friendly" that nobody can test.
- Splitting a system by the steps of a process instead of by the decisions likely to change.
- Classes that create their own databases, clocks and network clients, so they cannot be tested alone.
- Using design patterns for their own sake, adding layers no problem required.
- Choosing microservices for a small team and a young product, and drowning in operational work.
- Huge pull requests that reviewers can only skim, and reviews that argue about formatting a tool could fix.
- Comments that repeat the code, and documentation that is never updated.

## Key terms

- **functional requirement**: a statement of something the system must do.
- **non-functional requirement**: a required quality, such as performance, security or availability.
- **user story**: a short requirement written from a user's point of view, with acceptance criteria.
- **module**: a part of a system with a clear purpose and interface.
- **information hiding**: keeping a changeable design decision inside one module behind a stable interface.
- **coupling**: the degree to which modules depend on each other.
- **cohesion**: the degree to which the contents of a module belong together.
- **dependency injection**: giving a module its collaborators from outside instead of letting it create them.
- **design pattern**: a named, reusable solution to a common design problem.
- **layered architecture**: a structure in which each layer uses only the layer below.
- **client-server**: an architecture in which clients request services that servers provide.
- **Conway's law**: the observation that system structure mirrors the communication structure of the organisation that builds it.
- **code review**: other developers reading and commenting on a change before it is merged.

## Check yourself

1. Classify these as functional or non-functional: "users can reset their password by email"; "the service is available 99.9% of the time".
Answer: the first is functional; the second is non-functional (availability).

2. What was Parnas's main rule for dividing a system into modules?
Answer: each module should hide a design decision that is likely to change behind a stable interface (information hiding).

3. A class `Report` opens its own database connection and writes straight to the printer. Name the problem and one fix.
Answer: tight coupling to concrete collaborators; inject the data source and the output (dependency injection) so they can be replaced, for example by fakes in tests.

4. A module contains functions for sending SMS messages, resizing images and parsing dates. What is wrong?
Answer: low cohesion; it mixes unrelated responsibilities and should be split into focused modules.

5. Which pattern fits "the user can choose between several route-finding algorithms in a map app"?
Answer: Strategy, with each algorithm behind the same interface.

6. In a layered application, where should the rule "a loan can be renewed at most twice" live, and why?
Answer: in the service (business logic) layer, so it applies whatever the user interface or storage is, and can be tested on its own.

7. Two modules import each other. Why is that a problem, and how can it be fixed?
Answer: it is a dependency cycle, so neither can be understood, tested or reused separately; move the shared part into a third module, or invert one dependency, for example with events or an interface.

8. Give two things a good pull request description should contain.
Answer: why the change is being made, and how it was tested (also: any risks or follow-up work).

## Sources and further reading
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Requirements engineering", "Information hiding", "Coupling (computer programming)", "Cohesion (computer science)", "Software design pattern", "Multitier architecture", "Client–server model", "Conway's law" and "Code review".
- [MIT OpenCourseWare](https://ocw.mit.edu): the software construction and software engineering course materials, especially on specifications, abstract data types and design.
- [Python documentation](https://docs.python.org/3/): `typing.Protocol` for describing interfaces, and the `sqlite3` module.
- [Wikibooks](https://en.wikibooks.org): the "Computer Science Design Patterns" book and books on software engineering.
