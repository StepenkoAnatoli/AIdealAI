---
title: Automata and computability
subject: 0613/computer-science-theory
order: 1
levels: [7]
sources: [wikipedia-en, python-docs, arxiv]
further_reading: [mit-ocw, sicp]
---
# Automata and computability

What can a computer do in principle, given unlimited time and memory, and what can it never do? Theoretical computer science answers with simple mathematical models of machines. This lesson builds them up in order of power: finite automata and regular expressions, grammars and the Chomsky hierarchy, and Turing machines, the standard model of computation. It ends with the halting problem, Alan Turing's 1936 proof that some precise questions cannot be answered by any algorithm. These ideas sit behind regex engines, compilers and the limits of program analysis tools.

## Alphabets, strings and languages

The theory studies **decision problems** (yes/no questions), with inputs written as strings.

- An **alphabet** Σ is a finite set of symbols, such as `{0, 1}` or `{a, b}`.
- A **string** (or word) is a finite sequence of symbols. The empty string is written ε. The length of `abba` is 4.
- Σ* is the set of all strings over Σ, including ε.
- A **language** is any set of strings, finite or infinite. For example, `{ w over {0,1} : w is a binary number divisible by 3 }`.

A machine **recognises** a language if it says yes exactly on the strings in it. Any yes/no question can be phrased this way: "is this graph connected?" becomes "is this string, encoding a graph, in the language of connected graphs?". So asking which languages a machine can recognise is asking which problems it can solve.

## Finite automata

A **deterministic finite automaton (DFA)** is the simplest useful machine. It reads its input one symbol at a time, left to right, and has only a fixed, finite number of **states**; it has no other memory. Formally a DFA has five parts:

1. a finite set of states Q;
2. an alphabet Σ;
3. a **transition function** δ, which for each state and symbol gives the next state;
4. a start state;
5. a set of **accepting** states.

After reading the whole input, the DFA accepts if it is in an accepting state. Vending machines, traffic lights, the lexical analysers that split source code into tokens, and protocol handlers are all naturally finite-state machines.

A **nondeterministic finite automaton (NFA)** relaxes the rules: a symbol may lead to several next states or none, and ε-moves change state without reading anything. An NFA accepts if *some* sequence of choices ends in an accepting state. NFAs are often far smaller, yet no more powerful: Michael Rabin and Dana Scott showed in 1959 that the **subset construction**, whose states are sets of NFA states, converts any NFA into an equivalent DFA. The price can be size: an n-state NFA may need up to 2ⁿ DFA states, and for some languages this is unavoidable.

The languages recognised by finite automata are called the **regular languages**.

## Regular expressions and their limits

A **regular expression** describes a language by building it from single symbols with three operations:

- **union** `R | S`: strings matching R or S;
- **concatenation** `RS`: a string matching R followed by one matching S;
- **Kleene star** `R*`: zero or more strings matching R, joined together.

So `(a|b)*ab` describes all strings over `{a, b}` ending in `ab`. **Kleene's theorem**, from Stephen Kleene's work in the 1950s, says regular expressions and finite automata describe exactly the same languages: each can be converted into the other. Tools such as `grep` and lexer generators rely on this.

Finite memory means limits. The language `{ aⁿbⁿ : n ≥ 0 }` (some a's followed by the same number of b's) is **not** regular: checking the counts needs memory of n, which can be arbitrarily large, but a DFA has finitely many states. The formal tool is the **pumping lemma**: for every regular language there is a number p such that any string in it of length at least p can be split as xyz, with y non-empty and xy of length at most p, so that x yⁱ z is also in the language for every i ≥ 0. Worked example 3 uses it.

A practical warning: programming-language "regex" libraries are richer than the theory's regular expressions. **Back-references**, written `\1`, match "the same text again", recognising non-regular languages such as "a string written twice". Such features are also why some regex engines can take exponential time on unlucky patterns, a known source of denial-of-service bugs.

## Grammars and the Chomsky hierarchy

A **grammar** generates a language using rewriting rules. A **context-free grammar (CFG)** has rules whose left side is a single variable. For example:

```
S → a S b | ε
```

generates ε, `ab`, `aabb`, `aaabbb` and so on: exactly `{ aⁿbⁿ }`. CFGs describe nested structure such as balanced brackets, arithmetic expressions and the syntax of nearly every programming language, which is why parser generators take grammars as input. The matching machine is the **pushdown automaton**, a finite automaton plus an unbounded stack.

In 1956 the linguist Noam Chomsky arranged grammars into a hierarchy, each level strictly more powerful than the one before:

| Type | Grammar | Machine | Example language |
|---|---|---|---|
| 3 | regular | finite automaton | binary numbers divisible by 3 |
| 2 | context-free | pushdown automaton | `aⁿbⁿ`, balanced brackets |
| 1 | context-sensitive | linear-bounded automaton | `aⁿbⁿcⁿ` |
| 0 | unrestricted | Turing machine | any recognisable language |

`aⁿbⁿcⁿ` is beyond context-free grammars: a stack can match a's against b's, but the count is then used up and cannot be checked against the c's (a context-free pumping lemma makes this precise).

## Turing machines

In 1936 Alan Turing proposed a model of anything a person could compute mechanically with pencil and paper. A **Turing machine** has:

- a tape divided into cells, unbounded in both directions, each holding one symbol (blank cells hold a special blank symbol);
- a head that reads and writes one cell at a time and moves left or right;
- a finite set of states, including halting states, and a transition table: given the current state and the symbol under the head, write a symbol, move the head, and enter a new state.

Unlike a finite automaton, it has unlimited memory that can be read and rewritten. On a given input it may **accept**, **reject** or **run forever**. A language is **decidable** if some Turing machine always halts, accepting exactly its strings; it is **recognisable** (semi-decidable) if some machine accepts exactly its strings but may loop forever on the others.

Three facts make the model central:

- **Robustness.** Extra tapes, nondeterminism or random-access memory change speed but not *what* can be computed.
- **Universality.** Turing's **universal machine** takes the description of any machine M plus an input w and simulates M on w: the idea of the stored-program computer.
- **The Church–Turing thesis.** In the same year Alonzo Church defined computability with his lambda calculus; the definitions proved equivalent, as did several others. The thesis states that anything computable by an effective, step-by-step procedure is computable by a Turing machine. It concerns the informal notion of "algorithm", so it cannot be proved, but no counterexample is known. Every mainstream programming language, given unlimited memory, is **Turing-complete**: equal in power to a Turing machine.

## The halting problem

The **halting problem** asks: given a program P and an input w, does P eventually halt when run on w? Turing proved in 1936 that no algorithm can decide this for all P and w. (His paper answered a question David Hilbert had posed in 1928, the *Entscheidungsproblem*, also showing that no algorithm can decide every statement of first-order logic.)

The proof is by contradiction, using **diagonalisation**, the self-reference trick Georg Cantor had used to show some infinities are bigger than others.

1. Suppose a program `halts(P, w)` always returns true if P halts on w, and false otherwise.
2. Build a new program `trouble(P)`: it calls `halts(P, P)`, which asks whether P halts when given its own text as input. If the answer is true, `trouble` loops forever; if false, it halts.
3. Now run `trouble` on its own text. If `trouble(trouble)` halts, then `halts` said true, so `trouble` loops: contradiction. If it loops, then `halts` said false, so `trouble` halts: contradiction.
4. Every possibility contradicts itself, so the assumed `halts` cannot exist.

The halting problem is recognisable (run P on w and say yes if it stops) but not decidable; its complement is not even recognisable.

Other problems are then shown undecidable by **reduction**: if solving B would let you solve the halting problem, B is undecidable too. **Rice's theorem** generalises this sharply: every non-trivial property of what a program *computes* (its input-output behaviour), such as "does it ever print 42?" or "does it compute the squaring function?", is undecidable.

So no tool can perfectly detect all infinite loops, dead code or malware. Real analysers are still useful because they accept imperfection: they sometimes answer "don't know", or are **sound** (never miss a bug, but raise false alarms), or may miss some bugs.

A vivid illustration is the **busy beaver** function: the most steps any halting n-state, two-symbol Turing machine can take from a blank tape. It grows faster than any computable function. In July 2024 a collaborative online project announced a computer-checked proof that the five-state value is 47,176,870.

## Worked examples

**Example 1: a DFA for binary numbers divisible by 3.** Keep as the state the remainder of the number read so far, divided by 3. Reading a bit b after a prefix with value v gives the value 2v + b, so the remainder changes from r to (2r + b) mod 3. States 0, 1, 2; start and accept in 0.

| state | read 0 | read 1 |
|---|---|---|
| 0 | 0 | 1 |
| 1 | 2 | 0 |
| 2 | 1 | 2 |

Trace `1001` (nine): start 0; read 1 → 1; read 0 → 2; read 0 → 4 mod 3 = 1; read 1 → 3 mod 3 = 0. It ends in state 0, so it accepts, and 9 is divisible by 3. In Python:

```python
# DFA that accepts binary strings whose value is divisible by 3.
# State = remainder so far (0, 1 or 2). Reading bit b: r -> (2*r + b) % 3
delta = {
    (0, "0"): 0, (0, "1"): 1,
    (1, "0"): 2, (1, "1"): 0,
    (2, "0"): 1, (2, "1"): 2,
}
start, accepting = 0, {0}

def accepts(word):
    state = start
    for symbol in word:
        state = delta[(state, symbol)]
    return state in accepting

for w in ["0", "11", "110", "111", "1001", "10010", "10011"]:
    print(w, int(w, 2), accepts(w))
```

Output:

```
0 0 True
11 3 True
110 6 True
111 7 False
1001 9 True
10010 18 True
10011 19 False
```

Three states suffice for numbers of any length, because only the remainder matters.

**Example 2: regular expressions in practice, and where they exceed the theory.**

```python
import re

# Strings over {a, b} that end in "ab"
ends_ab = re.compile(r"[ab]*ab")
for w in ["ab", "aab", "abba", "babab", "b"]:
    print(w, bool(ends_ab.fullmatch(w)))

# Back-references go beyond regular languages: (x+)\1 matches "a string written twice"
twice = re.compile(r"([ab]+)\1")
print([w for w in ["abab", "abba", "aa", "aba"] if twice.fullmatch(w)])
```

Output:

```
ab True
aab True
abba False
babab True
b False
['abab', 'aa']
```

`[ab]*ab` is the textbook `(a|b)*ab`. The second pattern accepts `abab` (`ab` twice) and `aa` (`a` twice). Strings of the form ww form a language that is not regular (not even context-free), so Python's `re` engine goes beyond finite automata.

**Example 3: proving `{ aⁿbⁿ }` is not regular with the pumping lemma.** Suppose it were regular with pumping length p. Take s = aᵖbᵖ, which is in the language and has length 2p ≥ p. Any split s = xyz with |xy| ≤ p and |y| ≥ 1 has y made only of a's, because the first p symbols are all a's. Pumping once more gives xy²z, which has more a's than b's, so it is not in the language. This contradicts the lemma, so the language is not regular.

**Example 4: a Turing machine that adds 1 to a binary number.** The head walks right to the end of the number, then moves left turning 1s into 0s (the carry) until it finds a 0 or a blank, which it turns into 1.

```python
# A Turing machine that adds 1 to a binary number.
# rules[(state, symbol)] = (symbol_to_write, move, next_state); "_" is a blank.
rules = {
    ("right", "0"): ("0", +1, "right"),   # walk to the right end
    ("right", "1"): ("1", +1, "right"),
    ("right", "_"): ("_", -1, "carry"),
    ("carry", "1"): ("0", -1, "carry"),   # 1 plus carry = 0, carry on
    ("carry", "0"): ("1", 0, "halt"),     # 0 plus carry = 1, done
    ("carry", "_"): ("1", 0, "halt"),     # ran off the left end: new digit
}

def run(word):
    tape = dict(enumerate(word))
    head, state, steps = 0, "right", 0
    while state != "halt":
        symbol = tape.get(head, "_")
        write, move, state = rules[(state, symbol)]
        tape[head] = write
        head += move
        steps += 1
    cells = range(min(tape), max(tape) + 1)
    return "".join(tape[i] for i in cells).strip("_"), steps

for w in ["1011", "111", "0"]:
    print(w, "->", *run(w))
```

Output:

```
1011 -> 1100 8
111 -> 1000 8
0 -> 1 3
```

Check `1011` (eleven): 4 moves over the digits plus 1 on the blank = 5 steps; then 1 → 0, 1 → 0 and 0 → 1 with halt = 3 steps; total 8, giving `1100` (twelve). For `111` the carry runs off the left end and a new leading 1 is written: `1000` (eight). The tape is a dictionary, so it can grow either way.

## Common mistakes

- Thinking an NFA can recognise more languages than a DFA. It cannot; it may only be much smaller.
- Assuming that every pattern a programming language's regex library accepts describes a regular language. Back-references do not.
- In a pumping-lemma proof, choosing the split xyz yourself. The lemma only promises *some* split exists, so the argument must work for every allowed split.
- Saying "the halting problem is unsolvable for this program". Undecidability is about one algorithm for *all* programs; many individual programs are easily shown to halt.
- Confusing undecidable with slow: no algorithm solves an undecidable problem, whatever time it is given.
- Believing the Church–Turing thesis is a proved theorem; it links a mathematical model to an informal idea, so it cannot be proved.

## Key terms

- **language**: a set of strings.
- **DFA**: a machine with finitely many states and exactly one next state for each state and symbol.
- **NFA**: a finite automaton that may have several or no next states, or ε-moves; accepts if some path accepts.
- **regular language**: a language recognised by a finite automaton, equivalently described by a regular expression.
- **pumping lemma**: a property all regular languages have, used to prove a language is not regular.
- **context-free grammar**: rules rewriting single variables; generates languages recognised by pushdown automata.
- **Chomsky hierarchy**: the nested classes regular, context-free, context-sensitive and recursively enumerable.
- **Turing machine**: a finite control with an unbounded read-write tape.
- **decidable**: solvable by a machine that always halts with the right yes or no.
- **recognisable**: a machine says yes on exactly the members, but may run forever on non-members.
- **Church–Turing thesis**: the claim that Turing machines capture every effective procedure.
- **halting problem**: deciding whether a program halts on an input; undecidable.
- **reduction**: converting one problem into another to transfer (un)solvability.
- **Rice's theorem**: every non-trivial property of a program's behaviour is undecidable.

## Check yourself

1. In the divisible-by-3 DFA, which state is reached after reading `110`, and is it accepted?
Answer: 1 → state 1; 1 → (2 + 1) mod 3 = 0; 0 → 0; it ends in state 0, so it is accepted (110 is six).

2. Write a regular expression over `{0, 1}` for strings that contain `00` somewhere.
Answer: `(0|1)*00(0|1)*`.

3. Why can no DFA recognise the language of balanced brackets?
Answer: it must track the current nesting depth, which can be arbitrarily large, but a DFA has only finitely many states (a pumping-lemma argument makes this precise).

4. What does a pushdown automaton add to a finite automaton, and what does that let it recognise?
Answer: an unbounded stack; it can recognise context-free languages such as `aⁿbⁿ` and balanced brackets.

5. What is the difference between a decidable and a recognisable language?
Answer: for a decidable language a machine always halts with yes or no; for a recognisable one a machine halts with yes on members but may run forever on non-members.

6. In the halting proof, what does `trouble` do when given its own text?
Answer: it asks `halts(trouble, trouble)` and then does the opposite, which contradicts whatever answer `halts` gave.

7. A company claims its tool detects, for every possible program, whether it ever sends user data to the network. Why must this claim be exaggerated?
Answer: by Rice's theorem that is a non-trivial property of program behaviour, so no tool can decide it exactly for all programs; real tools must sometimes miss cases or raise false alarms.

## Sources and further reading
- [MIT OpenCourseWare](https://ocw.mit.edu): the course "Theory of Computation" (18.404J / 6.840J), lectures on finite automata, context-free languages, Turing machines and undecidability.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Deterministic finite automaton", "Kleene's theorem", "Pumping lemma for regular languages", "Chomsky hierarchy", "Turing machine", "Halting problem" and "Rice's theorem".
- [Abelson and Sussman, Structure and Interpretation of Computer Programs, 2nd ed.](https://mitpress.mit.edu/sites/default/files/sicp/index.html): section 4.1 on the metacircular evaluator, where exercise 4.15 asks the reader to prove the halting problem undecidable.
- [Python documentation](https://docs.python.org/3/): the "Regular Expression HOWTO".
- [arXiv preprints](https://arxiv.org): the 2025 paper "Determination of the fifth Busy Beaver value" by the bbchallenge collaboration.
