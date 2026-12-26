---
title: How computers run programs
subject: 0613/programming
order: 1
levels: [2, 3, 6]
sources: [wikipedia-en, python-docs]
further_reading: [think-python-2e, mit-ocw]
---
# How computers run programs

A computer is a machine that follows instructions very quickly and very exactly. Everything it does, from showing this page to playing a video, comes down to moving and changing patterns of 0s and 1s. This lesson follows a program from the text a person writes down to the electrical switching inside the processor. You will see how numbers and letters are stored in binary, what the processor (CPU) and memory each do, what the operating system is for, and how compilers and interpreters turn a programming language into something the hardware can run. Knowing this picture explains many puzzles later, such as why `0.1 + 0.2` is not exactly `0.3`.

## Bits, bytes and binary numbers

Inside a computer, information is held by tiny electronic switches called transistors. A switch is either on or off, so the natural unit of information is a **bit**, which has two values written 1 and 0. One bit is not much, but bits can be grouped. Eight bits make a **byte**, and a byte can hold 2^8 = 256 different patterns.

To store numbers with bits we use **binary**, the base-2 number system. In ordinary decimal (base 10) each place is worth ten times the place to its right: ones, tens, hundreds. In binary each place is worth twice the place to its right: 1, 2, 4, 8, 16, 32 and so on.

| Place value | 32 | 16 | 8 | 4 | 2 | 1 |
|---|---|---|---|---|---|---|
| Bit of 101101 | 1 | 0 | 1 | 1 | 0 | 1 |

So `101101` in binary is 32 + 8 + 4 + 1 = 45. To go the other way, divide by 2 repeatedly and read the remainders from the bottom up: 45 → 22 r1 → 11 r0 → 5 r1 → 2 r1 → 1 r0 → 0 r1, which gives 101101 again.

Long rows of bits are hard for people to read, so programmers often use **hexadecimal** (base 16). Each hex digit stands for exactly four bits, using the digits 0 to 9 and the letters a to f for 10 to 15. The byte `0010 1101` becomes `2d` in hex, because `0010` is 2 and `1101` is 13, written d.

Negative numbers are usually stored with a method called **two's complement**. In an 8-bit two's complement number the leftmost bit counts as −128 instead of +128, so the range is −128 to 127, and `11111111` means −1. A fixed number of bits holds only a limited range. Many languages use 32 or 64 bits for an integer and will "overflow" if a result does not fit. Python hides this by growing its integers as needed, which is why it can print 2^64 exactly.

Fractions are harder. Most computers store them as **floating-point** numbers, a kind of binary scientific notation defined by the IEEE 754 standard. Just as 1/3 cannot be written exactly in decimal, 1/10 cannot be written exactly in binary, so tiny rounding errors appear. This is not a bug in your program or in Python; it is how the hardware represents fractions.

## Text, pictures and sound are numbers too

A byte has no built-in meaning. The same pattern could be a number, part of a letter, part of a colour or part of a sound wave. The program reading it decides. To store text, every character is given a number called its **code point** by a standard. The oldest still in wide use is ASCII, in which `A` is 65 and `a` is 97. Today almost all software uses **Unicode**, which gives a code point to well over a hundred thousand characters from the world's writing systems, plus symbols and emoji. Unicode text is usually stored with the **UTF-8** encoding, which uses one byte for the ASCII characters and two to four bytes for the rest. That is why a file of English text and a file of Hebrew or Chinese text with the same number of characters can have different sizes.

Pictures are grids of **pixels**, each usually three numbers for red, green and blue light. Sound is the height of the sound wave measured thousands of times per second. File formats such as PNG, JPEG and MP3 are agreed ways of arranging and often compressing those numbers.

## The processor and the fetch–decode–execute cycle

The **central processing unit (CPU)** is the part that actually carries out instructions. It contains:

- an **arithmetic logic unit (ALU)** that adds, subtracts, compares and combines bits;
- a handful of very fast storage slots called **registers**;
- a **control unit** that steps through the program;
- a special register called the **program counter**, which holds the memory address of the next instruction.

Each kind of CPU understands a fixed set of simple instructions, its **instruction set**. Examples are "load a number from memory into a register", "add two registers", "store a register to memory" and "if the last comparison was zero, jump to another address". Common instruction-set families include x86-64 (most desktop and laptop PCs) and ARM (most phones and many newer laptops). A program written as raw instructions for one family will not run directly on the other.

The CPU runs a loop, over and over, for as long as it is switched on:

1. **Fetch**: read the instruction at the address in the program counter, then move the counter on.
2. **Decode**: work out which operation it is and which registers or addresses it uses.
3. **Execute**: do it, which may change a register, change memory or change the program counter (a jump).

The loop is paced by a **clock**. A 3 GHz processor's clock ticks three billion times per second. Modern CPUs have several cores, each running its own instruction stream and overlapping the stages of many instructions, but fetch, decode and execute is still the right basic model.

The idea that the program itself sits in memory alongside the data, so that the machine can load a new program as easily as new data, is called the **stored-program** design. It is often linked with John von Neumann, whose 1945 report on the EDVAC computer described it, and the layout is known as the von Neumann architecture.

## Memory and storage

A CPU is only useful if it has somewhere to keep the program and its data. Computers use a **memory hierarchy**, trading speed against size and cost:

| Level | Typical size | Speed | Keeps data when power is off? |
|---|---|---|---|
| Registers | a few dozen values | fastest | no |
| Cache (inside the CPU chip) | kilobytes to megabytes | very fast | no |
| Main memory (RAM) | gigabytes | fast | no |
| Storage (SSD or hard disk) | hundreds of gigabytes to terabytes | much slower | yes |

**RAM** (random-access memory) is a long row of numbered byte-sized cells. The number of a cell is its **address**. "Random access" means the CPU can jump to any address equally quickly, rather than reading from the start like a tape. RAM is **volatile**: its contents vanish when the power goes off, which is why unsaved work is lost in a power cut. **Storage** is non-volatile and keeps files, but it is far too slow to run a program from directly, so a program's file is copied into RAM before it starts.

The cache exists because RAM, though fast by human standards, is slow compared with the CPU. Recently used data is kept close at hand in the cache. So programs that work through neighbouring addresses in order often run much faster than ones that jump about.

## The operating system

You rarely talk to the hardware directly. Between your program and the hardware sits the **operating system (OS)**, such as Windows, macOS, Linux, Android or iOS. Its central part is called the **kernel**. The operating system has several jobs:

- **Running programs.** A running program is called a **process**. The OS loads it into memory, starts it, and switches the CPU between many processes so quickly that they seem to run at once. This switching is called **scheduling**.
- **Managing memory.** Each process gets its own address space, so one program cannot read or overwrite another program's memory by accident or on purpose.
- **Files.** The OS organises storage into files and folders and checks who is allowed to open each one.
- **Devices.** Keyboards, screens, network cards and printers are all different. The OS uses **drivers** to hide those differences behind a common interface.
- **Security.** It keeps track of users and their permissions.

When a program wants something only the OS may do, such as reading a file, it makes a **system call**: it asks the kernel, and the kernel does the work and reports back. When Python runs `open("notes.txt")`, the Python interpreter makes system calls to the OS underneath.

## Programming languages, compilers and interpreters

Machine code is just numbers, which is miserable for humans to write. **Assembly language** gives each instruction a short name such as `ADD` or `MOV`, but it is still one line per tiny step and tied to one instruction set. **High-level languages** such as Python, Java, C and JavaScript let you write `total = price * quantity` and let a tool work out the machine instructions.

A **programming language** is a precise set of rules for writing instructions. It has a **syntax** (which arrangements of symbols are allowed, like grammar) and **semantics** (what each allowed arrangement means). One missing bracket and the program is rejected.

There are two main ways to get from high-level code to running instructions:

- A **compiler** translates the whole program into another form, often machine code, before it runs. C, C++, Rust and Go are usually compiled to machine code. The result runs fast and the compiler can catch many mistakes early, but you need to compile again for each kind of processor and operating system.
- An **interpreter** reads the program and carries it out step by step as it goes. This makes it quick to try things, and the same program runs anywhere the interpreter exists, but there is extra work at run time.

Real systems often mix the two. The standard Python interpreter, CPython, first compiles your code into **bytecode**, a simple instruction set for an imaginary machine, and then a program called a virtual machine interprets that bytecode. Java compiles to bytecode for the Java Virtual Machine, which then uses **just-in-time (JIT)** compilation to turn frequently used parts into machine code while the program is running. JavaScript engines in web browsers also use JIT compilation. So "compiled language" and "interpreted language" describe the usual way a language is run, not something built into the language itself.

## Worked examples

**Example 1: converting between number bases.** By hand, 45 in decimal is 32 + 8 + 4 + 1, so its bits are 101101; split into groups of four from the right, `0010 1101` is `2d` in hex. Python has built-in functions to check this:

```python
n = 45
print(bin(n), hex(n))
print(int("101101", 2))
print(int("2d", 16))
print(f"{n:08b}")
```

Output:

```
0b101101 0x2d
45
45
00101101
```

`bin` and `hex` add the prefixes `0b` and `0x` so that you can tell the base. `int(text, base)` converts back. The format code `08b` pads the binary form to a full byte of 8 bits.

**Example 2: a pretend CPU.** This short Python program imitates the fetch–decode–execute cycle. Memory holds both the instructions (cells 0 to 4) and the data (cells 6 and 7), just like a stored-program computer. There is one register, `acc`, and a program counter, `pc`.

```python
# A tiny pretend CPU with one register (acc) and 8 memory cells.
memory = [
    ("LOAD", 6),    # 0: acc = memory[6]
    ("ADD", 7),     # 1: acc = acc + memory[7]
    ("STORE", 6),   # 2: memory[6] = acc
    ("PRINT", 6),   # 3: show memory[6]
    ("HALT", 0),    # 4: stop
    None,           # 5: unused
    20,             # 6: data
    22,             # 7: data
]
acc = 0
pc = 0  # program counter: address of the next instruction
while True:
    op, addr = memory[pc]          # fetch
    pc += 1
    if op == "LOAD":               # decode and execute
        acc = memory[addr]
    elif op == "ADD":
        acc = acc + memory[addr]
    elif op == "STORE":
        memory[addr] = acc
    elif op == "PRINT":
        print("memory[6] =", memory[addr])
    elif op == "HALT":
        break
print("instructions run:", pc)
```

Output:

```
memory[6] = 42
instructions run: 5
```

Trace it: LOAD puts 20 in `acc`; ADD makes it 20 + 22 = 42; STORE writes 42 back to cell 6; PRINT shows it; HALT stops the loop after the program counter has moved past five instructions.

**Example 3: text is stored as numbers.** `ord` gives a character's Unicode code point, and `.encode("utf-8")` gives the bytes actually stored.

```python
for text in ["A", "a", "é", "€"]:
    data = text.encode("utf-8")
    print(text, ord(text), list(data), len(data), "byte(s)")
```

Output:

```
A 65 [65] 1 byte(s)
a 97 [97] 1 byte(s)
é 233 [195, 169] 2 byte(s)
€ 8364 [226, 130, 172] 3 byte(s)
```

ASCII letters fit in one byte; other characters take more. The code point (233 for é) is the character's number; the encoding decides the stored bytes (195, 169).

**Example 4: seeing the bytecode.** Python's `dis` module shows the bytecode that CPython compiles a function into. The exact instructions change between Python versions; this output is from Python 3.13.

```python
import dis

def area(width, height):
    return width * height

dis.dis(area)
```

Output:

```
  3           RESUME                   0

  4           LOAD_FAST_LOAD_FAST      1 (width, height)
              BINARY_OP                5 (*)
              RETURN_VALUE
```

The left-hand numbers are source line numbers. The body reads: load both local variables, multiply, return the result.

**Example 5: floating-point rounding.**

```python
print(0.1 + 0.2)
print(0.1 + 0.2 == 0.3)
print(2 ** 64)
```

Output:

```
0.30000000000000004
False
18446744073709551616
```

Neither 0.1 nor 0.2 is exact in binary, so their sum is very slightly off. Whole numbers in Python, by contrast, are exact at any size.

## Common mistakes

- Thinking the computer "understands" a program. It only follows instructions exactly; if the instructions are wrong, it does the wrong thing quickly.
- Confusing memory (RAM, temporary, fast) with storage (disk or SSD, permanent, slower).
- Comparing floating-point numbers with `==`. Check whether they are close instead, for example with Python's `math.isclose`.
- Assuming one character is always one byte. That is only true for ASCII text in UTF-8.
- Believing a language is "compiled" or "interpreted" by nature. It depends on the implementation; Python itself compiles to bytecode first.

## Key terms

- **bit**: the smallest unit of information, 0 or 1.
- **byte**: a group of 8 bits, able to hold 256 different values.
- **binary**: the base-2 number system, where each place is worth twice the one to its right.
- **hexadecimal**: base 16, where each digit stands for four bits.
- **CPU**: the processor that fetches, decodes and executes instructions.
- **register**: a tiny, very fast storage slot inside the CPU.
- **program counter**: the register holding the address of the next instruction.
- **instruction set**: the fixed list of operations a family of CPUs understands.
- **RAM**: main memory; fast, addressable, and wiped when power is lost.
- **operating system**: the software that runs programs and manages memory, files, devices and security.
- **process**: a program while it is running.
- **system call**: a request from a program to the operating system kernel.
- **compiler**: a program that translates source code into another form before it runs.
- **interpreter**: a program that carries out source code or bytecode step by step.
- **bytecode**: instructions for a virtual machine rather than a real CPU.
- **Unicode / UTF-8**: the standard numbering of characters, and the most common way to store those numbers as bytes.

## Check yourself

1. What is the decimal value of the binary number `1101`?
Answer: 8 + 4 + 0 + 1 = 13.

2. How many different values can 8 bits hold, and what is the range of an 8-bit two's complement integer?
Answer: 256 values; the two's complement range is −128 to 127.

3. Name the three steps of the CPU's basic cycle and say what the program counter does.
Answer: fetch, decode, execute. The program counter holds the address of the next instruction and moves on after each fetch, unless a jump changes it.

4. Why does a computer have both RAM and an SSD rather than just one?
Answer: RAM is fast but volatile and costly, so it holds what is running now; the SSD is slower but large and keeps data without power, so it holds files.

5. Give two jobs of an operating system.
Answer: any two of scheduling processes, giving each process its own memory, managing files and permissions, and controlling devices through drivers.

6. What is the difference between a compiler and an interpreter, and which does CPython use?
Answer: a compiler translates the whole program before it runs; an interpreter carries it out step by step. CPython does both: it compiles to bytecode and then interprets the bytecode.

7. Why might the text "ש" take more bytes in a UTF-8 file than the letter "s"?
Answer: "s" is an ASCII character and takes one byte; the Hebrew letter has a larger code point, so UTF-8 needs two bytes for it.

## Sources and further reading
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Binary number", "Two's complement", "Instruction cycle", "Von Neumann architecture", "Operating system" and "UTF-8".
- [Python documentation](https://docs.python.org/3/): the `dis` module, and the tutorial appendix on floating-point arithmetic and its limits.
- [Allen Downey, Think Python 2e](https://greenteapress.com/wp/think-python-2e/): chapter 1, "The way of the program", on what programs and languages are.
- [MIT OpenCourseWare](https://ocw.mit.edu): introductory computer-systems and computation-structures courses for how processors and memory work.
