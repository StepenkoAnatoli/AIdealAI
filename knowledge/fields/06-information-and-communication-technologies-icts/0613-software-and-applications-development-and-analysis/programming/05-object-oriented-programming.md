---
title: Object-oriented programming
subject: 0613/programming
order: 5
levels: [3, 6]
sources: [python-docs, wikipedia-en, wikibooks]
further_reading: [think-python-2e, mit-ocw]
---
# Object-oriented programming

Object-oriented programming (OOP) is a way of organising a program around **objects**: bundles of data together with the operations that are allowed on that data. Most large programs in Java, C#, Kotlin, Python, C++ and Swift use it, so reading and designing classes is a core skill. Building on the short introduction in the lesson on functions and data structures, this lesson covers encapsulation, inheritance, polymorphism, interfaces and the advice "prefer composition over inheritance", with examples in Python and Java.

## Classes, objects and state

A **class** describes a kind of thing; an **object** (an **instance**) is one particular thing of that kind. A `Thermostat` class describes what every thermostat knows (its target temperature) and what it can do (change the target). Each thermostat object in a building has its own target.

The data held inside an object is its **state**, stored in **attributes** (Java calls them **fields**). The functions defined in a class are **methods**. When a method runs, it needs to know which object it is working on. Python passes that object explicitly as the first parameter, named `self` by convention. Java passes it implicitly and calls it `this`.

A special method builds new objects and sets their starting state. In Python this is `__init__`; in Java it is a **constructor**, a method with the same name as the class and no return type.

Why bother? An object lets you treat related values as one thing with rules. A date is not just three integers: the month must be 1 to 12 and the day must fit the month. If a date can only be changed through methods that check these rules, every date object stays valid. That idea is encapsulation.

## Encapsulation: guarding the rules

**Encapsulation** means keeping an object's internal data behind its methods, so that other code uses the object only through a small, well-defined public surface. The rule-checking code then lives in one place, and you can change how the data is stored without breaking the code that uses the class.

Java enforces this with **access modifiers**:

- `private`: visible only inside the class itself.
- no modifier ("package-private"): visible inside the same package.
- `protected`: visible in the package and in subclasses.
- `public`: visible everywhere.

A typical Java class makes its fields `private` and offers `public` methods. A `final` field can be set once, in the constructor, and never changed.

Python does not enforce privacy. Instead it uses a convention: a name starting with one underscore, such as `_balance`, means "internal, please do not touch". Python also offers **properties** (the `@property` decorator), which let code read and assign what looks like a plain attribute, such as `thermostat.target_c = 23`, while a method runs behind the scenes to check the value. You can start with a simple public attribute and add checks later without changing any calling code.

Think of a class's public surface as a promise that other code will depend on; keeping it small leaves you free to change the inside later.

## Inheritance: building on an existing class

**Inheritance** lets a new class (the **subclass**, **child** or **derived class**) be defined as an extension of an existing class (the **superclass**, **parent** or **base class**). The subclass automatically has the parent's attributes and methods, and it can:

- **add** new attributes and methods;
- **override** a method, giving its own version with the same name and parameters;
- **extend** a method by overriding it and calling the parent's version inside, with `super()` in Python or `super.method()` in Java.

Inheritance should model an **is-a** relationship. A manager is an employee; a square is a rectangle in geometry. The test is the **Liskov substitution principle**, named after the computer scientist Barbara Liskov: code that works with the parent class should keep working, without surprises, when given any subclass. If a subclass has to refuse or change the meaning of something the parent promises, the relationship is not really is-a.

The classic warning case is a mutable square. If `Rectangle` has `set_width` and `set_height`, a `Square` subclass must change both sides whenever one is set. Code that sets width 5 and height 4 and expects area 20 gets 16 from a square: the parent's promise is broken. (In the Java example below the sides are `final`, so the problem cannot arise.)

Java allows a class to extend only **one** class but to implement many interfaces. Python allows **multiple inheritance**, searching the parents in a fixed **method resolution order** (see `ClassName.__mro__`); it is easy to misuse, and many style guides limit it to small "mixin" classes.

## Polymorphism: one call, many behaviours

**Polymorphism** (Greek for "many shapes") means that the same call can run different code depending on the actual type of the object. If every employee object has a `monthly_pay` method, a payroll loop can call `person.monthly_pay()` on each without asking what kind of employee it is. Each class answers in its own way. This is also called **dynamic dispatch**: the method to run is chosen at run time from the object's real class.

The benefit is that new kinds of objects can be added without editing the code that uses them. Without polymorphism, a payroll function might contain a long `if type == "manager" ... elif type == "contractor" ...` chain that must be edited for every new kind of worker.

There are two main flavours in everyday languages:

- **Subtype polymorphism** (what this lesson focuses on): a variable of the parent or interface type can hold any subclass object, and calls go to the subclass's version.
- **Duck typing**, common in Python: no declared relationship is needed. If an object has a `send` method, you can call it ("if it walks like a duck and quacks like a duck, it is a duck"). The price is that a missing method shows up only when the program runs, whereas Java's compiler catches a misspelt method name before the program runs.

## Interfaces and abstract classes

An **interface** is a promise without (most of) the implementation: a list of methods that a class agrees to provide. In Java, `interface Shape { double area(); }` says "anything that is a `Shape` can tell you its area". A class signs the promise with `implements Shape`, and the compiler checks it supplies every required method. Since Java 8, interfaces can also hold **default methods** with a body, which implementing classes inherit unless they override them.

An **abstract class** sits between an interface and a normal class: it cannot be instantiated, may hold fields and finished methods, and marks other methods **abstract**, so subclasses must provide them.

Python has no `interface` keyword. It offers two tools instead:

- **Abstract base classes** from the standard `abc` module. A class that inherits from `ABC` and marks a method with `@abstractmethod` cannot be instantiated until a subclass provides that method.
- **Protocols** from the `typing` module, which describe the methods an object must have for a static type checker such as mypy, without requiring inheritance. They are duck typing made checkable.

Hence the advice to program "to an interface, not an implementation": a function that accepts any `Notifier` can be tested with a fake one and later used with email, text or push messages without being edited.

## Composition over inheritance

**Composition** means building an object out of other objects it holds as attributes: a **has-a** relationship. A car has an engine; an undo history has a list of steps. The outer object passes work to its parts, which is called **delegation**.

The advice "favour object composition over class inheritance" was made famous by the 1994 book *Design Patterns* by Gamma, Helm, Johnson and Vlissides. The reasons:

- **Looser coupling.** A subclass depends on its parent's details, such as protected fields and the order in which parent methods call each other, so a change to the parent can silently break it (the **fragile base class** problem). Composition depends only on the part's public methods.
- **Smaller surface.** A subclass inherits every public method of its parent, including ones that make no sense for it. Java's own `java.util.Stack` extends `Vector`, so a stack object also offers `insertElementAt`, which lets code put items in the middle of a "stack". Wrapping a list and exposing only `push` and `pop` avoids this.
- **Flexibility at run time.** A part can be swapped while the program runs (an electric motor for a petrol engine), and parts can be combined freely. With inheritance, every combination tends to need its own subclass: `PetrolCar`, `ElectricCar`, `PetrolVan`, `ElectricVan`, and so on.

Inheritance is still right for genuine is-a relationships with a stable parent. A reasonable rule of thumb: reach for an interface plus composition first, and use inheritance when the is-a and Liskov tests both clearly pass.

## Worked examples

**Example 1: inheritance, overriding and polymorphism in Python.**

```python
class Employee:
    def __init__(self, name, base_salary):
        self.name = name
        self.base_salary = base_salary

    def monthly_pay(self):
        return self.base_salary / 12

    def describe(self):
        return f"{self.name}: {self.monthly_pay():.2f} per month"

class Manager(Employee):
    def __init__(self, name, base_salary, bonus):
        super().__init__(name, base_salary)   # reuse the parent's setup
        self.bonus = bonus

    def monthly_pay(self):                    # override
        return super().monthly_pay() + self.bonus / 12

class Contractor(Employee):
    def __init__(self, name, hourly_rate, hours):
        super().__init__(name, 0)
        self.hourly_rate = hourly_rate
        self.hours = hours

    def monthly_pay(self):                    # override
        return self.hourly_rate * self.hours

staff = [Employee("Dana", 48000),
         Manager("Omer", 60000, 6000),
         Contractor("Lior", 50, 120)]
for person in staff:
    print(person.describe())
print(isinstance(staff[1], Employee), isinstance(staff[0], Manager))
```

Output:

```
Dana: 4000.00 per month
Omer: 5500.00 per month
Lior: 6000.00 per month
True False
```

Check the numbers: 48000 / 12 = 4000. For Omer, 60000 / 12 = 5000 plus 6000 / 12 = 500 gives 5500. For Lior, 50 × 120 = 6000. Notice that `describe` is written once, in `Employee`, yet it calls the right `monthly_pay` for each object: that is dynamic dispatch. A manager is an employee, but an employee is not necessarily a manager, hence `True False`. (Arguably a contractor is not an employee; a shared `Payable` interface would model this better.)

**Example 2: an abstract base class as an interface.**

```python
from abc import ABC, abstractmethod

class Notifier(ABC):
    @abstractmethod
    def send(self, to, text):
        """Deliver text to a recipient; return True on success."""

class EmailNotifier(Notifier):
    def send(self, to, text):
        print(f"email to {to}: {text}")
        return True

class SmsNotifier(Notifier):
    def send(self, to, text):
        print(f"sms to {to}: {text[:20]}")
        return True

def remind_all(notifier, people):
    return sum(notifier.send(p, "Your library book is due tomorrow") for p in people)

print(remind_all(EmailNotifier(), ["ana@example.com"]))
print(remind_all(SmsNotifier(), ["+100", "+200"]))
try:
    Notifier()
except TypeError as e:
    print("TypeError:", e)
```

Output (the wording of the last line is from Python 3.13; older versions phrase it slightly differently):

```
email to ana@example.com: Your library book is due tomorrow
1
sms to +100: Your library book is
sms to +200: Your library book is
2
TypeError: Can't instantiate abstract class Notifier without an implementation for abstract method 'send'
```

`remind_all` never mentions email or SMS. `sum` counts the `True` results as 1s, giving the number of messages sent; the SMS version keeps only the first 20 characters. A bare `Notifier` cannot be created, because it has an abstract method.

**Example 3: interface, inheritance and polymorphism in Java.**

```java
import java.util.List;

interface Shape {
    double area();
    default String describe() {
        return getClass().getSimpleName() + " with area " + String.format("%.2f", area());
    }
}

class Rectangle implements Shape {
    private final double width, height;          // private: hidden from other classes
    Rectangle(double width, double height) {
        if (width <= 0 || height <= 0) throw new IllegalArgumentException("sides must be positive");
        this.width = width;
        this.height = height;
    }
    public double area() { return width * height; }
}

class Square extends Rectangle {                 // inheritance
    Square(double side) { super(side, side); }
}

class Circle implements Shape {
    private final double radius;
    Circle(double radius) { this.radius = radius; }
    public double area() { return Math.PI * radius * radius; }
}

public class Shapes {
    public static void main(String[] args) {
        List<Shape> shapes = List.of(new Rectangle(3, 4), new Square(2.5), new Circle(1));
        double total = 0;
        for (Shape s : shapes) {                 // polymorphism: one call, many behaviours
            System.out.println(s.describe());
            total += s.area();
        }
        System.out.printf("total %.2f%n", total);
    }
}
```

Compiled with `javac Shapes.java` and run with `java Shapes`, it prints:

```
Rectangle with area 12.00
Square with area 6.25
Circle with area 3.14
total 21.39
```

Check: 3 × 4 = 12; 2.5 × 2.5 = 6.25; π × 1² ≈ 3.14159. The total is 12 + 6.25 + 3.14159 = 21.39159, shown as 21.39. `Square` inherits `area` unchanged, and `describe` comes from the interface's default method; `getClass()` returns the object's real class, so the square prints "Square".

**Example 4: composition in Java.**

```java
import java.util.ArrayList;
import java.util.List;

// Composition: an UndoHistory HAS a list, it is not a list.
class UndoHistory {
    private final List<String> steps = new ArrayList<>();
    private final int limit;

    UndoHistory(int limit) { this.limit = limit; }

    void record(String step) {
        steps.add(step);
        if (steps.size() > limit) steps.remove(0);   // forget the oldest
    }

    String undo() {
        if (steps.isEmpty()) return "nothing to undo";
        return "undo " + steps.remove(steps.size() - 1);
    }

    int size() { return steps.size(); }
}

public class UndoDemo {
    public static void main(String[] args) {
        UndoHistory h = new UndoHistory(3);
        for (String s : new String[] {"type A", "type B", "bold", "delete line"}) h.record(s);
        System.out.println(h.size());
        System.out.println(h.undo());
        System.out.println(h.undo());
        System.out.println(h.undo());
        System.out.println(h.undo());
    }
}
```

Output:

```
3
undo delete line
undo bold
undo type B
nothing to undo
```

Four steps are recorded with a limit of 3, so "type A" is dropped. Undo removes the most recent step each time. Had `UndoHistory` extended `ArrayList`, any caller could use `add(0, ...)` and break the limit rule; holding the list privately keeps it enforced.

## Common mistakes

- Making every attribute public and changing it from all over the program, so that no single place enforces the object's rules.
- Using inheritance just to reuse code without an is-a relationship (a `Car` extending `Engine`).
- Deep inheritance trees, where understanding one method means reading every ancestor.
- Overriding a method but changing what it promises, such as a subclass that throws an error for input the parent accepts (breaking Liskov substitution).
- Forgetting to call the parent's constructor (`super().__init__(...)` in Python), so the parent's attributes are never set.
- Writing `if isinstance(x, A) ... elif isinstance(x, B) ...` chains where a polymorphic method would do.
- Creating a class with one method and no state, where a plain function would do.

## Key terms

- **class**: a definition of a kind of object, listing its attributes and methods.
- **object (instance)**: one value created from a class, with its own state.
- **constructor**: the code that sets up a new object (`__init__` in Python).
- **encapsulation**: hiding an object's internal data behind methods that enforce its rules.
- **property**: in Python, an attribute whose reading or setting runs a method.
- **inheritance**: defining a class as an extension of another class.
- **override**: a subclass providing its own version of a parent's method.
- **polymorphism**: the same call running different code depending on the object's actual type.
- **dynamic dispatch**: choosing which method to run at run time from the object's class.
- **duck typing**: using an object based on the methods it has, not on its declared type.
- **interface**: a named set of methods a class promises to provide.
- **abstract class**: a class that cannot be instantiated and leaves some methods for subclasses.
- **composition**: building an object from other objects it holds (has-a).
- **Liskov substitution principle**: objects of a subclass should be usable anywhere the parent is expected, without surprises.

## Check yourself

1. What is the difference between a class and an object?
Answer: a class is the definition or blueprint; an object is one particular instance made from it, with its own state.

2. Why is a `private` field with a public `withdraw` method safer than a public `balance` field?
Answer: all changes must pass through `withdraw`, which can check the rules (for example no overdraft) in one place; a public field can be set to anything from anywhere.

3. In Example 1, why does `describe()` print 5500.00 for Omer even though `describe` is defined in `Employee`?
Answer: `describe` calls `self.monthly_pay()`, and dynamic dispatch picks the `Manager` version because Omer's object is a `Manager`.

4. Give one reason a mutable `Square` subclass of a mutable `Rectangle` can cause bugs.
Answer: code that sets width and height separately and expects area width × height gets a different answer from a square, so the square cannot safely stand in for a rectangle.

5. What is the difference between an interface and an abstract class in Java?
Answer: an interface lists methods a class promises to provide (and may have default methods) and a class can implement many; an abstract class can hold fields and finished methods, and a class can extend only one.

6. Is "a `Library` has many `Book`s" a case for inheritance or composition?
Answer: composition; it is a has-a relationship, so `Library` should hold a collection of books.

7. Name two advantages of composition over inheritance.
Answer: any two of: looser coupling, a smaller public surface, parts swappable at run time, no subclass needed for each combination.

8. What happens in Python if you try to create an object of a class that still has an `@abstractmethod`?
Answer: Python raises `TypeError` and refuses to create it.

## Sources and further reading
- [Python documentation](https://docs.python.org/3/): the tutorial chapter "Classes", the `abc` module, the `property` built-in and `typing.Protocol`.
- [Allen Downey, Think Python 2e](https://greenteapress.com/wp/think-python-2e/): chapters 15 to 18 on classes, objects, methods and inheritance.
- [MIT OpenCourseWare](https://ocw.mit.edu): the introductory computer science and programming in Python course, lectures on object-oriented programming and inheritance.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Object-oriented programming", "Liskov substitution principle", "Composition over inheritance" and "Interface (Java)".
- [Wikibooks](https://en.wikibooks.org): the "Java Programming" book's chapters on classes, interfaces and inheritance.
