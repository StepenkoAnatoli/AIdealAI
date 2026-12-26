---
title: How a processor works
subject: 0613/computer-architecture
order: 1
levels: [6]
sources: [wikipedia-en, wikibooks, python-docs]
further_reading: [mit-ocw]
---
# How a processor works

A processor is built from billions of tiny switches. This lesson climbs from the bottom: logic gates, binary arithmetic and the ways computers store negative numbers and fractions, the datapath that carries out one instruction, the instruction set that compilers target, and the two big tricks that make modern processors fast, pipelining and caches. By the end you can explain in outline what happens when a CPU runs `x = a + b`, and why two programs doing the same arithmetic can differ hugely in speed.

## Logic gates: computing with switches

A **transistor** in a digital chip acts as a switch controlled by a voltage. A few transistors wired together make a **logic gate**, a circuit whose output is a fixed function of its inputs, each being 0 (low voltage) or 1 (high voltage). NOT simply flips its input. The two-input gates are:

| a | b | AND | OR | XOR | NAND |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 1 | 1 | 1 |
| 1 | 1 | 1 | 1 | 0 | 0 |

These are **truth tables**; the algebra of combining them is **Boolean algebra**. NAND alone is enough to build every other gate, and therefore any logic function; for example `NOT a` is `a NAND a`.

Gates that only combine current inputs form **combinational logic**, such as an adder. Memory needs feedback: a **flip-flop** feeds its output back into itself so that it holds one bit. A row of flip-flops that all update together on the tick of a **clock** signal is a **register**. A processor is therefore two kinds of circuit: combinational logic that computes, and registers that hold results between clock ticks.

## Binary arithmetic with gates

Adding two bits gives a sum bit and a carry bit. From the table, the sum is `a XOR b` and the carry is `a AND b`; that circuit is a **half adder**. To add longer numbers each column must also take in the carry from the column to its right, which gives a **full adder**:

- sum = `a XOR b XOR carry_in`
- carry_out = `(a AND b) OR (carry_in AND (a XOR b))`

Chain four full adders, passing each carry to the next column, and you have a 4-bit **ripple-carry adder**, exactly like column addition on paper. Its weakness is speed: the top bit must wait for the carry to ripple through every column. Real processors use **carry-lookahead** designs that compute carries in parallel, spending gates to save time.

When a 4-bit adder computes 15 + 1, the answer 16 needs five bits, so the result bits are `0000` and a carry falls out of the top. This is **overflow**.

## Negative numbers: two's complement

Almost every modern processor stores signed integers in **two's complement**: in an n-bit number the top bit is worth minus 2^(n−1). In 8 bits the place values are −128, 64, 32, 16, 8, 4, 2, 1, so `00000101` is 5, `11111111` is −1, and the range runs from −128 (`10000000`) to 127 (`01111111`).

To negate a number, flip every bit and add 1. The great advantage is that one adder circuit adds signed and unsigned numbers alike, subtraction is just "negate and add", and there is only one zero. **Signed overflow** happens when two positives add up to something that looks negative, or two negatives to a positive. In C a 32-bit `int` runs from −2,147,483,648 to 2,147,483,647, and overflowing it is a classic bug.

## Fractions: floating point

For fractions and very large or small numbers, processors use **floating point**, a binary scientific notation. The IEEE 754 standard, followed by practically all current hardware, defines the common formats:

| Format | Sign | Exponent bits | Fraction bits | Bias |
|---|---|---|---|---|
| single (32-bit, C `float`) | 1 | 8 | 23 | 127 |
| double (64-bit, C `double`, Python `float`) | 1 | 11 | 52 | 1023 |

For ordinary (normalised) numbers the value is `(−1)^sign × 1.fraction × 2^(exponent − bias)`. The leading 1 is not stored, because it is always there, which gains a bit of precision for free. Special exponent patterns encode zero, infinity, "not a number" (NaN) and tiny **subnormal** numbers.

Most decimal fractions cannot be stored exactly: one tenth in binary is 0.000110011... repeating forever, so it is rounded. That is why adding 0.1 ten times does not give exactly 1.0, and why money is usually counted in whole cents or with decimal types.

## The datapath: carrying out one instruction

A CPU has two halves. The **datapath** moves and changes data: the **register file** (32 registers in RISC-V, for example), the **arithmetic logic unit (ALU)** that adds, subtracts, compares and does bitwise logic, the **program counter (PC)** holding the address of the next instruction, and the connections to memory. The **control unit** decodes each instruction and sets the switches in the datapath: which registers to read, which ALU operation to do, where the result goes.

Take the RISC-V instruction `add x5, x6, x7`, meaning "put x6 + x7 into x5". A simple design handles it in five steps:

1. **Fetch**: read the instruction at the address in the PC, and compute PC + 4.
2. **Decode**: split it into fields (operation, registers 6, 7 and 5) and read x6 and x7.
3. **Execute**: the ALU adds the two values.
4. **Memory**: nothing for an add; a load or store reads or writes data memory here.
5. **Write back**: put the result in x5.

A branch such as `beq x1, x2, label` uses the ALU to compare two registers and, if they are equal, loads the PC with the label's address instead of PC + 4. Every loop and `if` statement becomes this: a comparison and a change to the PC. In the simplest **single-cycle** design every instruction completes in one long clock tick, long enough for the slowest instruction, which wastes time. Pipelining fixes that.

## Instruction sets

The **instruction set architecture (ISA)** is the contract between hardware and software: the instructions, registers, memory addressing and the bit encoding of each instruction. Software compiled for an ISA runs on every chip implementing it. Well-known ISAs are x86-64 (most PCs and servers), ARM (most phones and many newer laptops) and RISC-V (an open standard anyone may implement without licence fees).

**RISC** designs (ARM, RISC-V) have fewer, simpler, fixed-length instructions, and only loads and stores touch memory. **CISC** designs (x86) have many instructions of varying length, some doing a lot of work and using memory operands directly. Modern x86 chips break complex instructions into simpler internal micro-operations, so the line between the styles has blurred.

## Pipelining

Think of laundry: while load 1 dries, load 2 can wash. Each load takes as long as before, but finished loads come out more often.

A **pipelined** processor does the same with instructions. The classic teaching design has five stages, IF (fetch), ID (decode), EX (execute), MEM (memory) and WB (write back), separated by pipeline registers:

| Cycle | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Instruction 1 | IF | ID | EX | MEM | WB | | |
| Instruction 2 | | IF | ID | EX | MEM | WB | |
| Instruction 3 | | | IF | ID | EX | MEM | WB |

With k stages, n instructions and no interruptions, a pipeline needs k + n − 1 cycles instead of k × n. Pipelining raises **throughput** (instructions finished per second), not the **latency** of one instruction. Interruptions are called **hazards**:

- **Data hazards**: an instruction needs a result not yet written. **Forwarding** passes the result straight from the ALU to the next instruction; when that is not enough (using a value just loaded from memory) the pipeline **stalls** for a cycle.
- **Control hazards**: after a branch the next instruction is unknown. CPUs use **branch prediction**, guessing from past behaviour and discarding the wrongly fetched work if the guess fails.
- **Structural hazards**: two instructions need the same hardware in the same cycle.

Fast cores also issue several instructions per cycle (**superscalar**) and run them **out of order** when their inputs are ready.

## Caches and the memory hierarchy

Main memory (DRAM) is far slower than the processor: a read takes on the order of 100 nanoseconds, while a core at a few gigahertz finishes a cycle in well under a nanosecond, so one trip to memory can cost hundreds of cycles. The answer is a **memory hierarchy**, rough figures varying by chip:

- registers: about a hundred values, usable within a cycle;
- L1 cache: tens of kilobytes per core, a few cycles;
- L2 cache: hundreds of kilobytes to a few megabytes, around ten cycles;
- L3 cache: several to tens of megabytes shared by cores, tens of cycles;
- DRAM: gigabytes, around 100 ns; SSD: terabytes, tens to hundreds of microseconds.

Caches work because programs show **locality**. **Temporal locality**: data used now is likely to be used again soon (a loop counter). **Spatial locality**: data near something just used is likely to be needed (the next array element).

A cache stores memory in fixed-size **lines** (64 bytes is common). On a **miss** the whole line is fetched, so the neighbours come along free. An address splits into the **offset** within the line, the **index** that picks a cache slot, and the **tag** that records which of the many memory blocks sharing that slot is present. In a **direct-mapped** cache each block has exactly one possible slot; a **set-associative** cache allows a few, reducing conflicts. A **replacement policy** such as least-recently-used chooses what to evict, and writes go either **write-through** (memory updated at once) or **write-back** (updated on eviction). The practical lesson: the order in which a program touches memory can change its speed many times over.

## Worked examples

**Example 1: a 4-bit adder built from gates.**

```python
def AND(a, b): return a & b
def OR(a, b):  return a | b
def XOR(a, b): return a ^ b

def full_adder(a, b, carry_in):
    s = XOR(XOR(a, b), carry_in)
    carry_out = OR(AND(a, b), AND(carry_in, XOR(a, b)))
    return s, carry_out

def add_4bit(x, y):
    carry = 0
    result = 0
    for i in range(4):                 # bit 0 first, like a ripple-carry adder
        a = (x >> i) & 1
        b = (y >> i) & 1
        s, carry = full_adder(a, b, carry)
        result |= s << i
    return result, carry

for x, y in [(5, 6), (9, 9), (15, 1)]:
    total, carry = add_4bit(x, y)
    print(f"{x:04b} + {y:04b} = {total:04b} carry {carry}  ({x}+{y}: 4-bit result {total})")
```

Output:

```
0101 + 0110 = 1011 carry 0  (5+6: 4-bit result 11)
1001 + 1001 = 0010 carry 1  (9+9: 4-bit result 2)
1111 + 0001 = 0000 carry 1  (15+1: 4-bit result 0)
```

5 + 6 = 11 fits. 9 + 9 = 18 = 16 + 2, so the four bits hold 2 and the carry holds the 16. 15 + 1 leaves all four bits zero: overflow.

**Example 2: two's complement by hand.** To find −5 in 8 bits: 5 is `00000101`; flip every bit to get `11111010`; add 1 to get `11111011`. Check: −128 + 64 + 32 + 16 + 8 + 2 + 1 = −5. Now add 100 + 50 in 8 bits: `01100100` + `00110010` = `10010110`. Read as two's complement that is −128 + 16 + 4 + 2 = −106, which is 150 − 256: signed overflow. In Python, `format(-5 & 0xFF, "08b")` prints `11111011`, a quick way to check such patterns.

**Example 3: looking inside a float.** Python's `struct` module can pack a number as a 32-bit IEEE 754 float and show its bits.

```python
import struct

def float_bits(x):
    (n,) = struct.unpack(">I", struct.pack(">f", x))   # 32-bit single precision
    b = format(n, "032b")
    return b[0], b[1:9], b[9:]

for x in [1.0, -2.5, 0.1]:
    sign, exp, frac = float_bits(x)
    print(f"{x:5}: sign {sign} exponent {exp} ({int(exp, 2) - 127:+d}) fraction {frac}")

print(struct.unpack(">f", struct.pack(">f", 0.1))[0])
```

Output:

```
  1.0: sign 0 exponent 01111111 (+0) fraction 00000000000000000000000
 -2.5: sign 1 exponent 10000000 (+1) fraction 01000000000000000000000
  0.1: sign 0 exponent 01111011 (-4) fraction 10011001100110011001101
0.10000000149011612
```

Check −2.5 = −1.25 × 2^1: the sign bit is 1, the stored exponent is 1 + 127 = 128 = `10000000`, and 0.25 is binary 0.01, so the fraction starts `01`. For 0.1 = 1.6 × 2^−4 the fraction is the repeating pattern of 0.6, rounded in the last bit, and reading it back gives 0.10000000149011612, not 0.1.

**Example 4: why access order matters.** This simulates a tiny direct-mapped cache of 8 lines of 16 bytes, reading 256 four-byte integers in two orders.

```python
BLOCK = 16          # bytes per cache line
LINES = 8           # a tiny direct-mapped cache: 8 lines x 16 bytes = 128 bytes

def run(addresses):
    tags = [None] * LINES
    hits = 0
    for addr in addresses:
        block = addr // BLOCK
        line = block % LINES          # which slot this block must live in
        tag = block // LINES          # which of the many blocks that share the slot
        if tags[line] == tag:
            hits += 1
        else:
            tags[line] = tag          # miss: fetch the block from memory
    return hits, len(addresses)

# 256 four-byte integers stored one after another, starting at address 0
sequential = [4 * i for i in range(256)]
# the same 256 integers, visited in a different order: jump 64 elements each time
strided = [4 * ((i * 64) % 256 + (i * 64) // 256) for i in range(256)]

for name, pattern in [("sequential", sequential), ("strided", strided)]:
    hits, total = run(pattern)
    print(f"{name:10s}: {hits} hits out of {total} ({100 * hits / total:.0f}%)")
```

Output:

```
sequential: 192 hits out of 256 (75%)
strided   : 0 hits out of 256 (0%)
```

Sequentially, each 16-byte line holds four integers: one miss, then three hits. The strided order reads elements 0, 64, 128, 192, 1, 65 and so on, 256 bytes (16 lines) apart, so they all land in the same slot and keep evicting each other.

## Common mistakes

- Thinking pipelining makes each instruction faster. It raises throughput; each instruction still passes through every stage.
- Forgetting that integer overflow wraps silently. In C, signed overflow is undefined behaviour, so the compiler may assume it never happens.
- Expecting `0.1 + 0.2 == 0.3` to be true in binary floating point.
- Confusing the ISA (the contract) with the microarchitecture (one chip design that meets it).
- Ignoring memory access order; walking an array in storage order is usually much faster than jumping around it.

## Key terms

- **logic gate**: a circuit computing a fixed Boolean function such as AND, OR, NOT or XOR.
- **full adder**: adds two bits and an incoming carry, giving a sum bit and a carry out.
- **two's complement**: the usual signed-integer format, where the top bit has negative weight.
- **floating point**: binary scientific notation with sign, exponent and fraction (IEEE 754).
- **datapath**: the registers, ALU and connections that move and transform data.
- **program counter**: the register holding the address of the next instruction.
- **instruction set architecture (ISA)**: the instructions, registers and encodings software relies on.
- **pipelining**: overlapping the stages of successive instructions to raise throughput.
- **hazard**: anything that stops the next instruction entering the pipeline on time.
- **cache line**: the fixed-size block that a cache loads and stores as a unit.
- **locality**: the tendency to reuse recent data (temporal) and nearby data (spatial).

## Check yourself

1. Which part of a half adder does XOR compute?
Answer: the sum bit (1 when exactly one input is 1); AND computes the carry.

2. What is −20 in 8-bit two's complement?
Answer: 20 is `00010100`; flip to `11101011`; add 1 to get `11101100`. Check: −128 + 64 + 32 + 8 + 4 = −20.

3. In 8-bit two's complement, what does 120 + 10 give and why?
Answer: 130 does not fit (the maximum is 127), so the result wraps to 130 − 256 = −126: signed overflow.

4. Why does IEEE 754 not store the leading 1 of the significand?
Answer: for normalised numbers it is always 1, so leaving it implicit gives one extra bit of precision.

5. Name the five stages of the classic RISC pipeline.
Answer: instruction fetch, decode and register read, execute, memory access, and write back.

6. A 5-stage pipeline runs 100 instructions with no stalls. How many cycles does it take, and what is the speed-up over running one instruction at a time?
Answer: 5 + 100 − 1 = 104 cycles, against 5 × 100 = 500, a speed-up of about 4.8, close to the ideal of 5.

7. Give one example each of temporal and spatial locality.
Answer: temporal: a loop counter used on every iteration; spatial: reading `a[i+1]` just after `a[i]`.

8. What do the tag, index and offset of an address do in a cache?
Answer: the offset picks the byte within the line, the index picks the cache slot (or set) to look in, and the tag is compared with the stored tag to check the slot holds the right block.

## Sources and further reading
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Logic gate", "Adder (electronics)", "Two's complement", "IEEE 754", "Instruction pipelining", "RISC-V" and "CPU cache".
- [Wikibooks](https://en.wikibooks.org): the books "Digital Circuits" and "Microprocessor Design" for gate-level and datapath detail.
- [MIT OpenCourseWare](https://ocw.mit.edu): computation-structures and computer-systems courses on datapaths, pipelines and caches.
- [Python documentation](https://docs.python.org/3/): the `struct` module used in Example 3, and the tutorial appendix "Floating-Point Arithmetic: Issues and Limitations".
