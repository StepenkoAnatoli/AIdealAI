---
title: Comparing programming languages
subject: 0613/programming
order: 8
levels: [3, 6]
sources: [python-docs, mdn, wikibooks, wikipedia-en]
further_reading: [mit-ocw]
---
# Comparing programming languages

Hundreds of programming languages are in use, yet a handful run most of the world's software. They differ in what they are designed for, how strictly they check types, how they manage memory and how fast their programs run. This lesson explains the usual dimensions of comparison, surveys eleven widely used languages (Python, JavaScript, Java, Kotlin, C, C++, C#, Go, Rust, SQL and the Unix shell), and writes the same small program in all of them. The aim is not to crown a winner but to help you pick a sensible tool and learn new languages faster.

## The dimensions that matter

When programmers compare languages, the same handful of questions come up.

**How is the program run?** A **compiled** language is translated into machine code ahead of time (C, C++, Go, Rust). An **interpreted** language is executed by another program, the interpreter (CPython runs Python this way, via bytecode). Java, Kotlin and C# sit in between: they compile to **bytecode** for a virtual machine, whose **just-in-time (JIT) compiler** turns the busiest parts into machine code while the program runs, as browser JavaScript engines also do. Strictly, "compiled" and "interpreted" describe implementations, not languages.

**How are types checked?**

- **Static typing**: every variable's type is known and checked before the program runs (Java, C, Go, Rust), so the compiler catches many mistakes.
- **Dynamic typing**: values carry types but variables do not, and checks happen at run time (Python, JavaScript, shell). Code is shorter and more flexible, but some mistakes only appear when that line executes.
- **Type inference**: a static language works out types itself, so you write less (`val x = 5` in Kotlin, `let x = 5` in Rust, `x := 5` in Go, `var x = 5` in Java and C#).
- **Strong versus weak** typing is a looser idea: how willing the language is to convert values silently (worked example 2).
- **Gradual typing** adds optional type annotations to a dynamic language: Python's type hints checked by tools such as mypy, and TypeScript, a typed superset of JavaScript.

**Who manages memory?** Manually (C, and C++ when written in an older style), with a **garbage collector** (Python, JavaScript, Java, Kotlin, C#, Go), or with compile-time **ownership** rules (Rust; modern C++ uses similar ideas through "smart pointers" but does not enforce them).

**What paradigm does it favour?** Procedural (C, shell), object-oriented (Java, C#), functional (ideas available in most modern languages) or declarative (SQL: you say *what* you want, not *how* to compute it).

**Speed.** Speed depends heavily on the program and implementation, so any ranking is rough. Broadly, C, C++ and Rust (machine code, no garbage collector) are usually fastest and most predictable; Go, Java, Kotlin and C# are usually close behind for long-running programs; modern JavaScript engines are often surprisingly quick; and CPython is usually much slower for pure computation, though Python programs often call fast C libraries such as NumPy. For speed of *writing* programs, the order is often reversed.

## Python, JavaScript and the shell: scripting and glue

**Python** (first released in 1991 by Guido van Rossum) is dynamically typed, garbage collected and known for readable, indentation-based syntax. It dominates data analysis, scientific computing and machine learning, and is common for web back ends, automation and teaching. Its huge library ecosystem is its biggest strength; the raw speed of pure Python code is its main weakness.

**JavaScript** (created in 1995 by Brendan Eich at Netscape; its standard is called ECMAScript) is the only language every web browser runs natively, so it is unavoidable for interactive web pages. With Node.js (since 2009) it also runs on servers. It is dynamically typed with many implicit conversions, which cause well-known surprises, so many teams write **TypeScript**, which adds static types and compiles to JavaScript.

**The Unix shell** (sh, bash, zsh) is the command language of Linux and macOS terminals. It starts other programs and connects them, for example with **pipes** (`|`) that send one program's output into another's input. Nearly everything is a string. It is excellent for short automation scripts and painful for anything complex, where quoting and spaces in file names cause constant bugs; a common rule of thumb is to switch to Python once a script needs real data structures or grows past a page.

## Java, Kotlin and C#: large applications on managed runtimes

**Java** (released by Sun Microsystems in the mid-1990s) is statically typed, object-oriented and garbage collected. It compiles to bytecode for the **Java Virtual Machine (JVM)**, so the same compiled program runs on any operating system with a JVM. It is a mainstay of business systems, back-end services and big-data tools, and was the original Android language. It is verbose compared with newer languages but has excellent tools and long-term stability.

**Kotlin** (version 1.0 released in 2016 by JetBrains) also runs on the JVM and mixes smoothly with Java code, but is much more concise. Its type system has **null safety**: a `String` can never be null, a `String?` can, and the compiler makes you handle the null case. In 2019 Google declared Android development "Kotlin-first".

**C#** ("C sharp", created at Microsoft around 2000) runs on the **.NET** runtime, open source and cross-platform since the mid-2010s. It is statically typed and garbage collected, with features such as LINQ for SQL-like queries over collections. It is widely used for Windows and business applications, web services, and games built with Unity.

## C, C++ and Rust: control and speed

**C** (early 1970s) is small and close to the hardware, with manual memory management through pointers. It is used for operating system kernels, embedded devices and low-level libraries, and almost every other language can call C code. The previous lesson covers its memory model and its dangers.

**C++** (developed by Bjarne Stroustrup from 1979, first commercially released in 1985) began as "C with classes" and grew into a very large language with templates (generic code), a rich standard library, and both low-level control and high-level abstraction. It powers game engines, browsers, databases and trading systems. It is complex, and keeps C's exposure to memory bugs unless its safer modern features are used consistently.

**Rust** (version 1.0 in 2015, originally sponsored by Mozilla) aims at the same jobs as C and C++ (speed, no garbage collector, low-level control) while guaranteeing memory safety through compile-time **ownership and borrowing** rules. The compiler is strict and the learning curve real, but whole classes of bugs become compile errors. It is increasingly used in operating systems, browsers, tools and cloud infrastructure.

## Go and SQL: two very different specialists

**Go** (announced by Google in 2009) was designed for simplicity and networked services. It is statically typed and garbage collected, compiles quickly to a single self-contained program, and has built-in lightweight concurrency: **goroutines** (very cheap threads) communicating through **channels**. It deliberately leaves out many features, so Go code from different teams looks much alike. Docker and Kubernetes, foundations of modern cloud computing, are written in Go.

**SQL** (Structured Query Language, developed at IBM in the 1970s and later standardised) is not general-purpose: it is the standard language of **relational databases**. It is **declarative**: you describe the rows you want (`SELECT name FROM students WHERE grade > 90`) and the database's query planner decides how to find them, using indexes where available. Every major relational database (PostgreSQL, MySQL, SQLite, SQL Server, Oracle) speaks SQL with its own extensions, and almost every application that stores data uses it.

## Summary table

| Language | Typical uses | Typing | Memory | Usual way to run |
|---|---|---|---|---|
| Python | data, ML, scripts, web back ends | dynamic, strong; optional hints | garbage collected | interpreter (bytecode) |
| JavaScript | web pages, web servers | dynamic, weak-ish | garbage collected | JIT in browser or Node.js |
| Java | business systems, back ends | static | garbage collected | bytecode on JVM, JIT |
| Kotlin | Android, JVM back ends | static, inferred, null-safe | garbage collected | bytecode on JVM, JIT |
| C | kernels, embedded, libraries | static, weak | manual | compiled to machine code |
| C++ | games, browsers, high-performance | static | manual / smart pointers | compiled to machine code |
| C# | Windows apps, web, Unity games | static | garbage collected | bytecode on .NET, JIT |
| Go | network services, cloud tools | static, inferred | garbage collected | compiled to machine code |
| Rust | systems, tools, safe low-level code | static, inferred | ownership (no GC) | compiled to machine code |
| SQL | querying relational databases | typed columns | managed by the database | run by the database engine |
| Shell | automation, gluing programs | almost untyped (strings) | managed by the shell | interpreter |

## Worked examples

**Example 1: the same program in eleven languages.** The task: given six temperature readings, 18, 21, 25, 19, 26 and 20, print their average to one decimal place and the maximum. By hand: 18 + 21 + 25 + 19 + 26 + 20 = 129, and 129 / 6 = 21.5; the maximum is 26. Every version below prints exactly:

```
avg=21.5 max=26
```

Python (run with `python3 temps.py`):

```python
temps = [18, 21, 25, 19, 26, 20]
avg = sum(temps) / len(temps)
print(f"avg={avg:.1f} max={max(temps)}")
```

JavaScript (run with `node temps.js`):

```javascript
const temps = [18, 21, 25, 19, 26, 20];
const avg = temps.reduce((a, b) => a + b, 0) / temps.length;
console.log(`avg=${avg.toFixed(1)} max=${Math.max(...temps)}`);
```

Java (file `Temps.java`; `javac Temps.java` then `java Temps`):

```java
public class Temps {
    public static void main(String[] args) {
        int[] temps = {18, 21, 25, 19, 26, 20};
        int sum = 0, max = temps[0];
        for (int t : temps) {
            sum += t;
            if (t > max) max = t;
        }
        double avg = (double) sum / temps.length;
        System.out.printf("avg=%.1f max=%d%n", avg, max);
    }
}
```

C (`gcc -std=c11 -Wall -o temps temps.c`):

```c
#include <stdio.h>

int main(void) {
    int temps[] = {18, 21, 25, 19, 26, 20};
    size_t n = sizeof temps / sizeof temps[0];
    int sum = 0, max = temps[0];
    for (size_t i = 0; i < n; i++) {
        sum += temps[i];
        if (temps[i] > max) max = temps[i];
    }
    printf("avg=%.1f max=%d\n", (double)sum / n, max);
    return 0;
}
```

C++ (`g++ -std=c++17 -o temps temps.cpp`):

```cpp
#include <algorithm>
#include <cstdio>
#include <numeric>
#include <vector>

int main() {
    std::vector<int> temps{18, 21, 25, 19, 26, 20};
    double avg = std::accumulate(temps.begin(), temps.end(), 0.0) / temps.size();
    int max = *std::max_element(temps.begin(), temps.end());
    std::printf("avg=%.1f max=%d\n", avg, max);
}
```

Go (`go run temps.go`):

```go
package main

import "fmt"

func main() {
	temps := []int{18, 21, 25, 19, 26, 20}
	sum, max := 0, temps[0]
	for _, t := range temps {
		sum += t
		if t > max {
			max = t
		}
	}
	avg := float64(sum) / float64(len(temps))
	fmt.Printf("avg=%.1f max=%d\n", avg, max)
}
```

Rust (`rustc temps.rs` then `./temps`):

```rust
fn main() {
    let temps = [18, 21, 25, 19, 26, 20];
    let sum: i32 = temps.iter().sum();
    let avg = sum as f64 / temps.len() as f64;
    let max = temps.iter().max().unwrap();
    println!("avg={:.1} max={}", avg, max);
}
```

SQL (tested in SQLite; the data must first be put in a table):

```sql
CREATE TABLE readings (temp INTEGER);
INSERT INTO readings VALUES (18), (21), (25), (19), (26), (20);
SELECT 'avg=' || ROUND(AVG(temp), 1) || ' max=' || MAX(temp) FROM readings;
```

Shell, using the standard `awk` tool for the arithmetic (run with `sh temps.sh`):

```sh
#!/bin/sh
printf '%s\n' 18 21 25 19 26 20 |
  awk '{ sum += $1; if (NR == 1 || $1 > max) max = $1 }
       END { printf "avg=%.1f max=%d\n", sum / NR, max }'
```

Kotlin (needs Kotlin 1.7 or later for `max()` on a list):

```kotlin
fun main() {
    val temps = listOf(18, 21, 25, 19, 26, 20)
    println("avg=%.1f max=%d".format(temps.average(), temps.max()))
}
```

C# (C# 9 or later, using top-level statements):

```csharp
using System;
using System.Linq;

int[] temps = { 18, 21, 25, 19, 26, 20 };
Console.WriteLine($"avg={temps.Average():F1} max={temps.Max()}");
```

What to notice:

- **Integer division.** In Java, C, Go and Rust, dividing two integers throws away the fraction (129 / 6 would give 21), so each converts to a floating-point type first: `(double)`, `float64(...)`, `as f64`. Python's `/` always gives a float; Python uses `//` for whole-number division.
- **Ceremony.** Java needs a class around `main`, C and C++ need `#include` lines, Go needs a package; Python, Kotlin, C# and SQL are the shortest.
- **Library help.** Most versions use built-in sum, average or max operations; the C, Java and Go versions write the loop by hand.
- **Declarative SQL.** The SQL version never says how to loop; `AVG` and `MAX` describe the result.
- **Locale.** Java's `printf`, Kotlin's `format` and C#'s `F1` follow the computer's regional settings, so on a machine set to, say, German they print `21,5` with a comma. The outputs above are for an English-language setting.

(The Python, JavaScript, Java, C, C++, Go, Rust, SQL and shell versions were all run to produce the output shown. The Kotlin and C# versions use only standard library calls but were not run for this lesson.)

**Example 2: the same mistake, caught at different times.** Mixing a string and a number:

```javascript
console.log("5" + 1, "5" - 1);
```

JavaScript prints `51 4`: `+` with a string concatenates, while `-` converts the string to a number. No error at all.

In Python, `"5" + 1` raises an error when that line runs:

```
TypeError: can only concatenate str (not "int") to str
```

In Java, `int n = "5";` never runs at all. The compiler rejects it:

```
error: incompatible types: String cannot be converted to int
```

Go's compiler similarly reports `cannot use "5" (untyped string constant) as int value in variable declaration`. That is weak versus strong and dynamic versus static typing in practice: the same mistake is accepted silently, caught at run time, or caught before the program can run. (Java does allow `"5" + 1`, meaning string concatenation; what it rejects is a string in an `int` variable.)

## Common mistakes

- Choosing a language for raw speed when the program mostly waits for a network or disk; ecosystem, team skills and safety usually matter more.
- Assuming that because two languages share syntax (Java and JavaScript, C and C++) they behave alike. Java and JavaScript are unrelated in design despite the name.
- Forgetting integer division in statically typed languages and getting 21 instead of 21.5.
- Writing long programs in shell script; quoting and error handling become unmanageable. Move to Python or another general-purpose language.
- Building SQL queries by gluing user input into strings, which allows **SQL injection**. Use parameterised queries.

## Key terms

- **compiler**: a program that translates source code into another form, often machine code, before it runs.
- **interpreter**: a program that executes source code or bytecode directly.
- **bytecode**: a compact intermediate code run by a virtual machine.
- **virtual machine (JVM, .NET)**: a runtime that executes bytecode and manages memory.
- **JIT compilation**: compiling frequently used code to machine code while the program runs.
- **static typing**: types checked before the program runs.
- **dynamic typing**: types checked while the program runs.
- **type inference**: the compiler working out types the programmer did not write.
- **strong / weak typing**: how strictly a language avoids silent conversions between types.
- **garbage collector**: a runtime component that frees memory no longer in use.
- **null safety**: a type system that distinguishes values that may be null from those that cannot.
- **declarative language**: one where you state the desired result, not the steps (SQL).
- **goroutine**: Go's lightweight concurrent function.
- **pipe**: a shell connection sending one program's output to another's input.

## Check yourself

1. Name two languages that compile to bytecode for a virtual machine.
Answer: any two of Java, Kotlin (both JVM) and C# (.NET).

2. What is the difference between static and dynamic typing?
Answer: static typing checks types before the program runs; dynamic typing checks them while it runs, when each operation happens.

3. Which language would you normally use to ask a relational database for all customers in a given city, and why is it called declarative?
Answer: SQL; you describe the rows you want and the database decides how to find them.

4. Why does the Java version of the temperature program cast `sum` to `double` before dividing?
Answer: dividing two `int`s in Java discards the fraction, giving 21 instead of 21.5.

5. What does `"5" - 1` give in JavaScript, and what does `"5" + 1` give?
Answer: the number 4, and the string "51".

6. Which two languages in this lesson aim at C-like speed without a garbage collector, and how does one of them avoid memory bugs?
Answer: C++ and Rust (C as well, but it is the original); Rust uses compile-time ownership and borrowing rules to guarantee memory safety.

7. What feature of Kotlin's type system helps prevent null-pointer errors?
Answer: null safety: ordinary types cannot hold null, and types marked with `?` must be checked before use.

## Sources and further reading
- [Python documentation](https://docs.python.org/3/): the tutorial, and the "typing" module for gradual typing.
- [MDN Web Docs](https://developer.mozilla.org): the JavaScript guide, especially "Grammar and types" and the pages on type coercion and equality.
- [Wikibooks](https://en.wikibooks.org): the books "Python Programming", "C Programming", "C++ Programming", "Java Programming" and "Structured Query Language" for introductions to those languages.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Comparison of programming languages", "Type system", "Just-in-time compilation" and the main article for each language.
- [MIT OpenCourseWare](https://ocw.mit.edu): introductory courses in Python, Java and C, and the course on database systems for SQL.
