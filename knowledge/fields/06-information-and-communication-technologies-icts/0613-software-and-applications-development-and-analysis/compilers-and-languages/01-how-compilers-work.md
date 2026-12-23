---
title: How compilers work
subject: 0613/compilers-and-languages
order: 1
levels: [6, 7]
sources: [wikipedia-en, python-docs, wikibooks]
further_reading: [sicp]
---
# How compilers work

Source code is just text until a compiler or interpreter gives it meaning. This lesson follows source code through the same stages that real language tools use: **lexing** turns characters into tokens, **parsing** turns tokens into a syntax tree, and then the tree is either **interpreted** directly or **compiled** into lower-level code. Along the way it explains grammars and operator precedence, type systems, and garbage collection, the automatic memory management behind languages such as Python and Java. The centrepiece is a small, complete calculator language in Python.

## The pipeline of a language implementation

A compiler is usually described as a sequence of phases, each turning one representation of the program into another:

1. **Lexical analysis (lexing)**: group characters into **tokens** such as numbers, names, operators and keywords, dropping spaces and comments.
2. **Parsing (syntax analysis)**: check the tokens against the language's grammar and build a **syntax tree**.
3. **Semantic analysis**: work out what names refer to and check rules the grammar cannot express, especially types.
4. **Intermediate representation (IR)**: translate the tree into a simpler, machine-independent form.
5. **Optimisation**: rewrite the IR to run faster or use less memory without changing its meaning.
6. **Code generation**: produce machine code or bytecode, choosing instructions and assigning values to registers.

The first three phases form the **front end**, which depends on the source language; the last ones form the **back end**, which depends on the target machine. Sharing one IR lets many languages reuse one back end; the LLVM project, used by Clang, Rust and Swift among others, is a well-known example. IBM's FORTRAN compiler of 1957 was an early proof that compiled code could compete with hand-written assembly.

## Lexing

A **lexer** (or scanner) reads characters left to right and emits tokens. In `price * (1 + rate)` the tokens are NAME `price`, OP `*`, OP `(`, NUM `1`, OP `+`, NAME `rate`, OP `)`. Token patterns are usually given as **regular expressions**: a number is one or more digits with an optional decimal part, a name is a letter or underscore followed by letters, digits or underscores. By the **longest match** rule, `count2` is one name and `>=` one operator.

The lexer catches errors such as an unexpected `#` or an unclosed string, and spares the parser from thinking about spaces.

## Grammars and parsing

A **grammar** says which sequences of tokens form valid programs. Grammars for programming languages are usually **context-free** and written in a notation descended from **Backus–Naur form (BNF)**. Each rule says how a construct can be built from smaller ones. The calculator below uses:

```
statement := NAME '=' expr | expr
expr      := term (('+' | '-') term)*
term      := unary (('*' | '/') unary)*
unary     := '-' unary | atom
atom      := NUM | NAME | '(' expr ')'
```

The layering encodes **precedence**: because an `expr` is made of `term`s, and a `term` of `unary`s, multiplication binds more tightly than addition, so `1 + 2 * 3` means `1 + (2 * 3)`. The loops in `expr` and `term`, building the tree from the left, encode **left associativity**, so `10 - 4 - 3` means `(10 - 4) - 3 = 3`, not `10 - (4 - 3) = 9`. A grammar allowing two trees for one input is **ambiguous**, which designers avoid.

The parser's output is an **abstract syntax tree (AST)**: brackets, which only guided grouping, disappear, and each operator becomes a node with its operands as children.

A **recursive-descent parser** has one function per grammar rule; it is easy to write by hand and common in production compilers. **Parser generators** such as yacc instead build parsers from a grammar file.

## Interpreters and compilers

Once you have a tree, there are two broad ways to run it.

- A **tree-walking interpreter** visits the tree recursively: to evaluate a `+` node, evaluate both children and add the results. It is simple and starts instantly, but it repeats the work of inspecting the tree every time code runs.
- A **compiler** translates the tree once into another language, such as machine code or **bytecode** for a virtual machine, which then runs without the tree.

Real systems often combine them. CPython compiles source to bytecode and interprets the bytecode on a **stack machine**, where instructions push values onto a stack and pop their operands from it. Java and JavaScript engines start by interpreting and then **just-in-time (JIT)** compile frequently run code to machine code. So "compiled" and "interpreted" describe implementations, not languages.

Typical optimisations: **constant folding** computes `60 * 60` at compile time; **dead-code elimination** removes code that can never run; **inlining** replaces a call to a small function with its body. Each must keep the program's meaning exactly.

## Type systems

A **type** describes what a value is and what can be done with it. A **type system** is the set of rules that catches operations that make no sense, such as dividing a string by a list.

- **Static typing** checks types before the program runs, at compile time (C, Java, Rust, Go, Haskell). Errors are found early and the compiler can generate faster code, at the cost of more declarations.
- **Dynamic typing** checks types while the program runs, attached to values rather than variables (Python, JavaScript, Ruby). Code is shorter and more flexible, but a type error may lurk until that line runs. In Python, a function `add(a, b)` returning `a + b` works for `add(2, 3)` and `add("2", "3")`, but `add("2", 3)` raises `TypeError` only when that call happens.

"Strong" and "weak" typing are looser terms about how much a language converts between types on its own. Python refuses `"2" + 3`; JavaScript quietly turns it into the string `"23"`. Many statically typed languages use **type inference** to work out types without declarations; the Hindley–Milner algorithm used by ML-family languages can infer the most general type of a whole program. Python sits in between with **optional type hints**, which the interpreter ignores but external checkers such as mypy verify before you run the code.

A type checker is itself a tree walk, computing each node's type from its children's types.

## Garbage collection

Programs create objects constantly; something must free the memory of objects no longer needed. In C the programmer calls `free`, which leads to **memory leaks** (forgetting to free) and **dangling pointers** (using memory after freeing it). Many languages instead use a **garbage collector (GC)**, which frees objects that can no longer be reached.

An object is **reachable** if a chain of references leads to it from a **root**: a global variable, a local variable of a running function, or a register. Everything unreachable is garbage, because no code can ever use it again. The two main techniques are:

- **Reference counting**: each object counts the references to it, and is freed the moment its count drops to zero. Memory is reclaimed promptly, but each assignment costs a little, and a **cycle** of objects pointing at each other never reaches zero on its own.
- **Tracing**: periodically start from the roots and follow every reference, **marking** what is reached, then **sweep** away the rest (**mark-and-sweep**). Cycles are no problem. **Copying** and **generational** collectors refine this, using the observation that most objects die young.

CPython uses reference counting plus a generational cycle detector in the `gc` module; Java's virtual machines use tracing collectors. Rust takes a third route: its **ownership** rules let the compiler decide at compile time where each value is freed, with no collector at run time.

## Worked examples

**Example 1: a working calculator interpreter.** Save this as `calc.py`. It has a lexer, a recursive-descent parser for the grammar above, and a tree-walking evaluator with variables.

```python
import re

TOKEN = re.compile(r"\s*(?:(\d+\.?\d*)|([A-Za-z_]\w*)|(.))")

def tokenize(text):
    tokens = []
    for number, name, op in TOKEN.findall(text):
        if number:
            tokens.append(("NUM", float(number)))
        elif name:
            tokens.append(("NAME", name))
        elif op.strip():
            if op not in "+-*/()=":
                raise SyntaxError(f"unexpected character {op!r}")
            tokens.append(("OP", op))
    tokens.append(("END", None))
    return tokens

class Parser:
    """Recursive descent: one method per rule of the grammar above."""
    def __init__(self, tokens):
        self.tokens, self.pos = tokens, 0
    def peek(self):
        return self.tokens[self.pos]
    def take(self, kind, value=None):
        tok = self.peek()
        if tok[0] != kind or (value is not None and tok[1] != value):
            found = "end of input" if tok[0] == "END" else repr(tok[1])
            raise SyntaxError(f"expected {value or kind}, found {found}")
        self.pos += 1
        return tok
    def statement(self):
        if self.peek()[0] == "NAME" and self.tokens[self.pos + 1] == ("OP", "="):
            name = self.take("NAME")[1]
            self.take("OP", "=")
            tree = ("assign", name, self.expr())
        else:
            tree = self.expr()
        self.take("END")
        return tree
    def expr(self):
        left = self.term()
        while self.peek() in (("OP", "+"), ("OP", "-")):
            op = self.take("OP")[1]
            left = (op, left, self.term())        # left-associative
        return left
    def term(self):
        left = self.unary()
        while self.peek() in (("OP", "*"), ("OP", "/")):
            op = self.take("OP")[1]
            left = (op, left, self.unary())
        return left
    def unary(self):
        if self.peek() == ("OP", "-"):
            self.take("OP", "-")
            return ("neg", self.unary())
        return self.atom()
    def atom(self):
        kind, value = self.peek()
        if kind == "NUM":
            self.pos += 1
            return ("num", value)
        if kind == "NAME":
            self.pos += 1
            return ("var", value)
        self.take("OP", "(")
        inner = self.expr()
        self.take("OP", ")")
        return inner

def evaluate(tree, env):
    kind = tree[0]
    if kind == "num":
        return tree[1]
    if kind == "var":
        if tree[1] not in env:
            raise NameError(f"undefined variable {tree[1]!r}")
        return env[tree[1]]
    if kind == "neg":
        return -evaluate(tree[1], env)
    if kind == "assign":
        env[tree[1]] = evaluate(tree[2], env)
        return env[tree[1]]
    a, b = evaluate(tree[1], env), evaluate(tree[2], env)
    if kind == "+":
        return a + b
    if kind == "-":
        return a - b
    if kind == "*":
        return a * b
    if b == 0:
        raise ZeroDivisionError("division by zero")
    return a / b

def run(line, env):
    try:
        return evaluate(Parser(tokenize(line)).statement(), env)
    except (SyntaxError, NameError, ZeroDivisionError) as err:
        return f"error: {err}"

if __name__ == "__main__":
    print(tokenize("2 * (x + 1)"))
    print(Parser(tokenize("1 + 2 * 3 - 4")).statement())
    env = {}
    for line in ["1 + 2 * 3", "(1 + 2) * 3", "10 - 4 - 3", "rate = 0.2",
                 "price = 50", "price * (1 + rate)", "-price / 4",
                 "total + 1", "2 * (3 + ", "7 / 0"]:
        print(f"{line:20} => {run(line, env)}")
```

Output:

```
[('NUM', 2.0), ('OP', '*'), ('OP', '('), ('NAME', 'x'), ('OP', '+'), ('NUM', 1.0), ('OP', ')'), ('END', None)]
('-', ('+', ('num', 1.0), ('*', ('num', 2.0), ('num', 3.0))), ('num', 4.0))
1 + 2 * 3            => 7.0
(1 + 2) * 3          => 9.0
10 - 4 - 3           => 3.0
rate = 0.2           => 0.2
price = 50           => 50.0
price * (1 + rate)   => 60.0
-price / 4           => -12.5
total + 1            => error: undefined variable 'total'
2 * (3 +             => error: expected (, found end of input
7 / 0                => error: division by zero
```

Check by hand: `1 + 2 * 3 - 4` parses as `(1 + (2 * 3)) - 4`, so `-` is at the root of the second line's tree. `10 - 4 - 3` gives 3, confirming left associativity. `price * (1 + rate)` is 50 × 1.2 = 60, and `-price / 4` is −12.5. The last three lines show an unknown name (found at run time), a syntax error (found before anything runs) and an arithmetic error.

**Example 2: compiling instead of interpreting.** This reuses the lexer and parser from `calc.py`, but turns the tree into instructions for a stack machine, then runs those instructions.

```python
from calc import tokenize, Parser

def compile_tree(tree, code):
    """Turn a syntax tree into instructions for a simple stack machine."""
    kind = tree[0]
    if kind == "num":
        code.append(("PUSH", tree[1]))
    elif kind == "var":
        code.append(("LOAD", tree[1]))
    elif kind == "neg":
        compile_tree(tree[1], code)
        code.append(("NEG",))
    else:                                  # binary operator: left, right, then operate
        compile_tree(tree[1], code)
        compile_tree(tree[2], code)
        code.append(({"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV"}[kind],))
    return code

def execute(code, env):
    stack = []
    for instr in code:
        op = instr[0]
        if op == "PUSH":
            stack.append(instr[1])
        elif op == "LOAD":
            stack.append(env[instr[1]])
        elif op == "NEG":
            stack.append(-stack.pop())
        else:                              # ADD, SUB, MUL or DIV
            b, a = stack.pop(), stack.pop()
            if op == "ADD":
                stack.append(a + b)
            elif op == "SUB":
                stack.append(a - b)
            elif op == "MUL":
                stack.append(a * b)
            else:
                stack.append(a / b)
    return stack.pop()

code = compile_tree(Parser(tokenize("(x + 2) * -y")).statement(), [])
for instr in code:
    print(*instr)
print("result:", execute(code, {"x": 3.0, "y": 4.0}))
```

Output:

```
LOAD x
PUSH 2.0
ADD
LOAD y
NEG
MUL
result: -20.0
```

The compiler walks the tree once, emitting each operator after its operands (postfix order). The machine then needs no tree: with x = 3 and y = 4 the stack goes [3], [3, 2], [5], [5, 4], [5, −4], [−20]. This is how CPython's bytecode works in principle.

**Example 3: reference counting and its blind spot.** A **weak reference** lets us watch an object without keeping it alive. Automatic cycle collection is switched off so that the output is the same every time.

```python
import gc, weakref

gc.disable()                        # switch off automatic cycle collection for the demo

class Node:
    def __init__(self, name):
        self.name, self.other = name, None

def report(ref):
    return "alive" if ref() is not None else "freed"

a = Node("a")
ra = weakref.ref(a)                 # a weak reference does not keep the object alive
del a                               # last strong reference gone
print("plain object after del:", report(ra))

b, c = Node("b"), Node("c")
b.other, c.other = c, b             # b and c point at each other: a cycle
rb = weakref.ref(b)
del b, c
print("cycle after del:       ", report(rb))
gc.collect()                        # run the cycle detector by hand
print("cycle after collect:   ", report(rb))
```

Output:

```
plain object after del: freed
cycle after del:        alive
cycle after collect:    freed
```

The plain object is freed the instant its count hits zero. The two nodes in a cycle keep each other's counts at 1 though nothing can reach them; only the cycle detector frees them.

**Example 4: mark-and-sweep by hand.**

```python
# A heap of objects and the references between them
heap = {"A": ["B"], "B": ["C"], "C": [], "D": ["E"], "E": ["D"], "F": ["C"]}
roots = ["A"]                       # e.g. variables currently in scope

def mark(roots):
    marked, stack = set(), list(roots)
    while stack:
        obj = stack.pop()
        if obj not in marked:
            marked.add(obj)
            stack.extend(heap[obj])     # follow every reference
    return marked

live = mark(roots)
garbage = sorted(set(heap) - live)      # sweep: everything unmarked
print("live:", sorted(live))
print("garbage:", garbage)
```

Output:

```
live: ['A', 'B', 'C']
garbage: ['D', 'E', 'F']
```

From root A the marker reaches B and C. D and E point only at each other, and nothing points at F, so all three are swept: reachability, not "is anything pointing at me", decides.

## Common mistakes

- Thinking precedence is decided by the evaluator. It is decided by the shape of the grammar and therefore of the tree.
- Writing a left-recursive rule such as `expr := expr '+' term` in a recursive-descent parser, which makes the function call itself forever; use a loop instead.
- Saying a language "is interpreted". Implementations interpret or compile; Python is compiled to bytecode first.
- Assuming dynamic typing means no types; they are just checked later.
- Believing a garbage collector prevents all leaks; objects still reachable through a forgotten cache stay.

## Key terms

- **lexer**: the phase that turns characters into tokens.
- **grammar**: rules defining which token sequences are valid programs.
- **precedence and associativity**: rules for grouping operators when brackets are absent.
- **abstract syntax tree (AST)**: a tree of the program's structure, without punctuation.
- **interpreter**: a program that executes source code or a tree or bytecode directly.
- **compiler**: a program that translates code into another language before it runs.
- **static / dynamic typing**: checking types before running, or while running.
- **type inference**: working out types without explicit declarations.
- **garbage collection**: automatically freeing objects that are no longer reachable.
- **reference counting**: freeing an object when the number of references to it falls to zero.
- **mark-and-sweep**: tracing reachable objects from the roots and freeing the rest.

## Check yourself

1. What tokens does a lexer produce for `total=x*2`?
Answer: NAME `total`, OP `=`, NAME `x`, OP `*`, NUM `2` (and an end marker).

2. Using the calculator's grammar, how is `2 * 3 + 4 * 5` grouped, and what is its value?
Answer: `(2 * 3) + (4 * 5)` = 6 + 20 = 26, because `*` is handled one level deeper than `+`.

3. What does `8 / 4 / 2` give with left associativity, and what would right associativity give?
Answer: left: (8 / 4) / 2 = 1; right: 8 / (4 / 2) = 4.

4. Write the stack-machine code for `(a - 1) * b`.
Answer: LOAD a, PUSH 1, SUB, LOAD b, MUL.

5. Give one advantage of static typing and one of dynamic typing.
Answer: static: errors found before running and faster code; dynamic: shorter, more flexible code that is quick to try.

6. Why can pure reference counting not free two objects that refer only to each other?
Answer: each keeps the other's count at 1, so neither count reaches zero, even though no root can reach them.

7. In Example 4, which objects become garbage if the root list changes to `["D"]`?
Answer: D reaches E, and E reaches D, so A, B, C and F are garbage.

## Sources and further reading
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Compiler", "Lexical analysis", "Recursive descent parser", "Backus–Naur form", "Type system" and "Garbage collection (computer science)".
- [Python documentation](https://docs.python.org/3/): the `re`, `gc` and `weakref` modules, the `dis` module for seeing CPython bytecode, and the `ast` module, which shows Python's own syntax trees.
- [Abelson and Sussman, Structure and Interpretation of Computer Programs, 2nd ed.](https://mitpress.mit.edu/sites/default/files/sicp/index.html): chapter 4 builds an evaluator for a language inside itself, and chapter 5 a register machine and compiler.
- [Wikibooks](https://en.wikibooks.org): the book "Compiler Construction" for the phases in more detail.
